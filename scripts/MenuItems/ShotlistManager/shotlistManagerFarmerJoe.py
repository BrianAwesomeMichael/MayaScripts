"""FarmerJoe submission for Shotlist Manager (called from shotlistManagerRenderFarm.mel).

Writes a job straight into the farm folder, exactly like `python -m farmerjoe submit-maya`
(farmerjoe/farm.py Farm.submit). Kept standalone so it runs in any Maya's Python (2.7 or 3)
without installing anything. If farm.py's job layout changes, change it here too.
"""
from __future__ import print_function

import datetime
import errno
import io
import json
import os
import subprocess
import uuid

INT_KEYS = ("priority", "packet", "timeout_min", "conc")
JOB_DEFAULTS = {
    "priority": 50, "packet": 10, "timeout_min": 120, "conc": 1,
    "pool": None, "group": None, "access": {"mode": "block", "list": []}, "paused": False,
    "smart_pool": False,
}


def smart_pools_ticked():
    """The Shotlist Manager's "Smart Pools" checkbox (the Deadline page's optionVar SMDL_SmartSubmission;
    on when it was never set, like the MEL). On FarmerJoe it means: slow PCs take this scene's light passes
    (mattes, AO, fresnel, UV…) first, fast PCs the heavy layers — see farmerjoe/smart.py."""
    try:
        import maya.cmds as cmds
        if not cmds.optionVar(exists="SMDL_SmartSubmission"):
            return True
        return int(cmds.optionVar(q="SMDL_SmartSubmission")) == 1
    except Exception:   # not inside Maya (tests) or no optionVar: leave it off
        return False


def replace_ticked():
    """The FarmerJoe page's "Update Layers on Farm" checkbox (optionVar SMFJ_Replace; on when never set).
    The job is then written with "replace": true, and FarmerJoe itself (any worker or Monitor - see
    farmerjoe/farm.py apply_replacements) takes the older job for the same layer off the farm: same job
    code, scene file name, shot and layer, whether it was finished, waiting or rendering."""
    try:
        import maya.cmds as cmds
        if not cmds.optionVar(exists="SMFJ_Replace"):
            return True
        return int(cmds.optionVar(q="SMFJ_Replace")) == 1
    except Exception:   # not inside Maya (tests): leave it off
        return False


def _now_iso():
    now = datetime.datetime.now()
    try:
        return now.astimezone().isoformat(timespec="seconds")
    except (AttributeError, TypeError):  # Python 2
        return now.replace(microsecond=0).isoformat()


def _read_settings(root):
    try:
        with io.open(os.path.join(root, "settings.json"), "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def check_farm(root):
    """'' if the farm folder looks right, otherwise a message for the artist."""
    if not root:
        return "No FarmerJoe farm folder set (Settings > FarmerJoe Farm Folder)."
    if not os.path.isdir(os.path.join(root, "jobs")):
        return "No FarmerJoe farm at %s (there's no jobs folder). Is the drive connected?" % root
    return ""


def saved_seconds_ago(path):
    """How long ago the scene file was last written (-1 if it can't be told)."""
    try:
        import time
        ago = time.time() - os.path.getmtime(path)
        return -1.0 if ago < -30 else max(0.0, ago)     # far in the future: clocks disagree, so ask
    except Exception:
        return -1.0


def names(root, which):
    """Pool or group names from settings.json, for the option menus."""
    return sorted((_read_settings(root).get(which) or {}).keys())


def parse_frames(spec):
    """Same rules as farmerjoe.fsutil.parse_frames; raises ValueError on junk."""
    frames = set()
    for part in str(spec).replace(" ", "").split(","):
        if not part:
            continue
        step = 1
        if "x" in part:
            part, step_s = part.split("x", 1)
            step = max(1, int(step_s))
        idx = part.find("-", 1)
        if idx > 0:
            a, b = int(part[:idx]), int(part[idx + 1:])
            if b < a:
                a, b = b, a
            frames.update(range(a, b + 1, step))
        else:
            frames.add(int(part))
    if not frames:
        raise ValueError("no frames in %r" % spec)
    return sorted(frames)


def build_spec(pairs):
    """MEL passes a flat list [key, value, key, value, ...] of strings."""
    spec = {}
    for i in range(0, len(pairs) - 1, 2):
        key, value = pairs[i], pairs[i + 1]
        if value is None or value == "":
            continue
        if key in INT_KEYS:
            value = int(float(value))
        elif key in ("paused", "smart_pool", "replace"):
            value = value in ("1", "true", "True")
        elif key in ("only", "block"):
            hosts = [h.strip().upper() for h in value.replace(";", ",").split(",") if h.strip()]
            if hosts and "access" not in spec:   # "only these" wins over "never these"
                spec["access"] = {"mode": "allow" if key == "only" else "block", "list": hosts}
            continue
        spec[key] = value
    return spec


# ---------------------------------------------------------------- submit log
# Every FarmerJoe submit from the Shotlist Manager leaves a plain-text file in <farm>/submit_logs/<date>/
# (on this PC, under Maya's app dir, when the farm can't be reached): what was asked for, the warnings the
# artist was shown, and what happened to each layer - so a failed submit can be looked at afterwards.
_notes = []          # [(time, text)] warnings/answers since the last log was written
_attempts = []       # [(time, pairs, result, traceback or "")]


def note(text):
    """MEL calls this for every warning it shows (and the answer given)."""
    _notes.append((datetime.datetime.now().strftime("%H:%M:%S"), text))
    del _notes[:-50]
    return ""


def _maya_info():
    try:
        import maya.cmds as cmds
        return {"maya": cmds.about(version=True), "scene": cmds.file(q=True, sn=True) or "(not saved)",
                "unsaved changes": bool(cmds.file(q=True, modified=True)),
                "project": cmds.workspace(q=True, rd=True),
                "renderer": cmds.getAttr("defaultRenderGlobals.currentRenderer"),
                "shared drive setting": cmds.optionVar(q="SMRF_SharedDrive")
                if cmds.optionVar(exists="SMRF_SharedDrive") else "(never set)"}
    except Exception as e:
        return {"maya": "? (%s)" % e}


def write_log(root, summary):
    """Write what happened since the last log (notes + attempts) and start again. Returns the file path."""
    global _notes, _attempts
    notes, attempts, _notes, _attempts = _notes, _attempts, [], []
    failed = (not attempts or "FAILED" in summary or "SKIPPED" in summary
              or any(str(r).startswith("ERROR") or tb for _t, _p, r, tb in attempts))
    now = datetime.datetime.now()
    host = os.environ.get("COMPUTERNAME", "") or "PC"
    lines = ["FarmerJoe submit from the Maya Shotlist Manager", "=" * 48,
             "When:      %s" % now.strftime("%Y-%m-%d %H:%M:%S"),
             "PC:        %s   (Windows user %s)" % (host, os.environ.get("USERNAME", "?")),
             "Farm:      %s" % root, "Result:    %s" % summary, ""]
    for k, v in sorted(_maya_info().items()):
        lines.append("%-22s %s" % (k + ":", v))
    lines += ["", "Warnings and questions shown to the artist:"]
    lines += ["  %s  %s" % n for n in notes] or ["  (none)"]
    lines += ["", "Layers (%d):" % len(attempts)]
    for t, pairs, result, tb in attempts:
        spec = dict((pairs[i], pairs[i + 1]) for i in range(0, len(pairs) - 1, 2))
        lines.append("")
        lines.append("  %s  %s -> %s" % (t, spec.get("layer") or spec.get("render_layer") or "?", result))
        for k in ("render_layer", "camera", "frames", "output_dir", "output_prefix", "version", "priority",
                  "packet", "pool", "group", "only", "block", "paused"):
            if spec.get(k) not in (None, ""):
                lines.append("        %-14s %s" % (k, spec[k]))
        if tb:
            lines += ["        " + x for x in tb.rstrip().splitlines()]
    text = "\n".join(lines) + "\n"
    name = "%s_%s_%s.txt" % (now.strftime("%H%M%S"), host, "FAILED" if failed else "ok")
    for folder in (os.path.join(root or "", "submit_logs", now.strftime("%Y-%m-%d")) if root else None,
                   os.path.join(os.environ.get("MAYA_APP_DIR") or os.path.expanduser("~"), "FarmerJoe_submit_logs")):
        if not folder:
            continue
        try:
            if not os.path.isdir(folder):
                os.makedirs(folder)
            path = os.path.join(folder, name)
            with io.open(path, "w", encoding="utf-8") as f:
                f.write(text if isinstance(text, type(u"")) else text.decode("utf-8", "replace"))
            return path
        except Exception:
            continue
    return ""


def submit(root, pairs):
    """Create one job folder. Returns the job id, or 'ERROR: ...'. (Remembered for write_log.)"""
    result, tb = "", ""
    try:
        result = _submit(root, pairs)
    except Exception as e:  # report to MEL instead of throwing a Python traceback at the artist
        import traceback
        result, tb = "ERROR: %s" % e, traceback.format_exc()
    _attempts.append((datetime.datetime.now().strftime("%H:%M:%S"), list(pairs), result, tb))
    return result


def _submit(root, pairs):
    if True:
        problem = check_farm(root)
        if problem:
            return "ERROR: " + problem
        spec = build_spec(pairs)
        for need in ("scene", "frames", "layer"):
            if not spec.get(need):
                return "ERROR: missing %s" % need
        parse_frames(spec["frames"])
        spec.setdefault("app", "maya")
        if "smart_pool" not in spec:
            spec["smart_pool"] = smart_pools_ticked()
        if "replace" not in spec:
            spec["replace"] = replace_ticked()
        spec.setdefault("submitted", _now_iso())
        spec.setdefault("owner", os.environ.get("USERNAME") or os.environ.get("USER") or "unknown")
        spec.setdefault("submitted_from", os.environ.get("COMPUTERNAME", ""))
        for k, v in JOB_DEFAULTS.items():
            spec.setdefault(k, v)

        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        safe = "_".join(str(spec.get(k, "")) for k in ("job_code", "shot", "layer") if spec.get(k))
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in safe)[:80]
        job_id = "%s_%s_%s" % (stamp, safe or "job", uuid.uuid4().hex[:4])
        path = os.path.join(root, "jobs", job_id)
        os.makedirs(os.path.join(path, "packets"))
        os.makedirs(os.path.join(path, "logs"))
        spec["id"] = job_id

        # create-new, so two submits can never share a job folder
        try:
            fd = os.open(os.path.join(path, "job.json"), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except OSError as e:
            if e.errno == errno.EEXIST:
                return "ERROR: job id collision " + job_id
            raise
        with io.open(fd, "w", encoding="utf-8") as f:
            text = json.dumps(spec, ensure_ascii=False)
            if not isinstance(text, type(u"")):
                text = text.decode("utf-8")
            f.write(text)
        return job_id


def open_monitor(launcher):
    """Start the FarmerJoe Monitor (path to 'FarmerJoe Monitor.pyw')."""
    if not launcher or not os.path.isfile(launcher):
        return "ERROR: Monitor not found: %s (Settings > Set FarmerJoe Monitor Location)" % launcher
    try:
        os.startfile(launcher)
        return "ok"
    except Exception as e:
        try:
            subprocess.Popen(["pythonw", launcher], cwd=os.path.dirname(launcher))
            return "ok"
        except Exception:
            return "ERROR: %s" % e
