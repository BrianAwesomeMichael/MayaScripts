# -*- coding: utf-8 -*-
"""
Logs that an artist worked on a project in the Meditech project database (192.168.1.201).

The SAME file is used by Maya and Cinema 4D - keep the copies in sync:
    Z:/_SharedResources/Maya/scripts/python/meditech_project_log.py
    Z:/_SharedResources/C4d/Prefs/2026/plugins/BM_PLUGINS/ShotlistManager/meditech_project_log.py
(After Effects has the same logic in ExtendScript, in Comp Clipboard / Brand Manager / Build Default Project.)

The job code comes from the scene's path, like the Maya asset publisher:
    Z:/Abbott/ABB269 - Title/... -> "ABB269"
The artist and the software are merged into the project's job_artists / job_software by
J:/htdocs/Meditech/AddAEInfoToDatabase.php - once per job, artist and software on this machine.
Never in the way: no job folder, no name or no server just skips it, and the request runs in
a background thread so the app never waits on the network.

    Maya:  import meditech_project_log; meditech_project_log.log_from_maya("Shotlist Manager")
    C4D:   import meditech_project_log; meditech_project_log.log_from_c4d(doc, "Shotlist Manager")
"""

import json
import os
import re
import sys
import threading

try:  # Python 3
    from urllib.request import urlopen
    from urllib.parse import urlencode
except ImportError:  # Python 2 (old Maya)
    from urllib2 import urlopen
    from urllib import urlencode

LOG_URL = "http://192.168.1.201/Meditech/AddAEInfoToDatabase.php"
TIMEOUT = 4  # seconds

# Once per app session, even when the server can't be reached. Kept on sys so reloading this
# module (the Shotlist Managers reload their modules) doesn't forget it.
if not hasattr(sys, "_meditech_project_log"):
    sys._meditech_project_log = {"tried": set(), "asked": False}
_session = sys._meditech_project_log
_tried = _session["tried"]


def _ask_once():
    """True the first time in this app session - the artist is asked for a name only once."""
    if _session["asked"]:
        return False
    _session["asked"] = True
    return True


def job_code(path):
    """The job code from a file path: Z:/Abbott/ABB269 - Title/... -> "ABB269", else ""."""
    if not path:
        return ""
    path = path.replace("\\", "/")
    path = re.sub(r"^//[^/]+/[^/]+", "X:", path)  # \\server\share -> a drive
    parts = path.split("/")
    if len(parts) < 4:
        return ""
    code = parts[2].split(" - ")[0].strip().upper()
    if re.match(r"^[A-Z0-9_\-]{2,20}$", code) and re.search(r"\d", code):
        return code
    return ""


def clean_name(name):
    return re.sub(r"\s+", " ", (name or "").strip())


def _done_file():
    folder = os.path.join(os.path.expanduser("~"), ".meditech")
    return folder, os.path.join(folder, "project_log.json")


def _load_done():
    try:
        with open(_done_file()[1], "r") as f:
            return json.load(f)
    except Exception:
        return {}


def _save_done(key):
    try:
        folder, path = _done_file()
        if not os.path.isdir(folder):
            os.makedirs(folder)
        done = _load_done()
        done[key] = 1
        with open(path, "w") as f:
            json.dump(done, f, indent=1)
    except Exception:
        pass


def log_artist(path, artist, software, tool, report=None):
    """Logs artist + software on the job of `path` (in the background). report(message) is
    called with the server's answer (from the background thread - only print in it)."""
    job = job_code(path)
    artist = clean_name(artist)
    if not job or not artist:
        return False
    key = "%s|%s|%s" % (job, re.sub(r"[^a-z0-9]", "", artist.lower()), software)
    if key in _tried or key in _load_done():
        return False
    _tried.add(key)

    def send():
        try:
            query = urlencode({"job_code": job, "artist": artist, "software": software, "tool": tool})
            reply = urlopen(LOG_URL + "?" + query, timeout=TIMEOUT).read()
            data = json.loads(reply.decode("utf-8") if isinstance(reply, bytes) else reply)
            if data.get("ok"):
                _save_done(key)
                message = "Logged %s on %s (%s)" % (artist, job, software)
            else:
                message = "Project log: %s" % data.get("error", "no answer")
        except Exception as e:
            message = "Project log: couldn't reach the server (%s)" % e
        if report:
            try:
                report(message)
            except Exception:
                pass

    thread = threading.Thread(target=send)
    thread.daemon = True
    thread.start()
    return True


# ---------------------------------------------------------------------------------------------
# Maya - the artist name is the one from the Publish Assets settings (PA_Assets).

MAYA_ARTIST_OPTIONVAR = "PA_Option_Settings_ArtistName"


def maya_artist_name(ask=True):
    import maya.cmds as cmds
    name = ""
    if cmds.optionVar(exists=MAYA_ARTIST_OPTIONVAR):
        name = clean_name(str(cmds.optionVar(q=MAYA_ARTIST_OPTIONVAR)))
    if not name and ask and not cmds.about(batch=True) and _ask_once():
        result = cmds.promptDialog(title="Artist", button=["OK", "Not now"], defaultButton="OK",
                                   cancelButton="Not now", dismissString="Not now",
                                   message="Your name (First Last) - it's logged on the projects you work on:")
        if result == "OK":
            name = clean_name(cmds.promptDialog(q=True, text=True))
            if name:
                cmds.optionVar(sv=(MAYA_ARTIST_OPTIONVAR, name))
    return name


def log_from_maya(tool):
    try:
        import maya.cmds as cmds
        path = cmds.file(q=True, sceneName=True)
        if not job_code(path):
            return False

        def report(message):
            print("// %s: %s" % (tool, message))
        return log_artist(path, maya_artist_name(), "Maya", tool, report)
    except Exception as e:
        print("// %s: project log skipped (%s)" % (tool, e))
        return False


# ---------------------------------------------------------------------------------------------
# Cinema 4D - the artist name is the one from the Asset Manager settings.

C4D_SETTINGS_FILE = "AssetManagerSettings.json"
C4D_ARTIST_KEY = "PS_ARTIST_NAME"


def _c4d_settings_path():
    import c4d
    return os.path.join(c4d.storage.GeGetC4DPath(c4d.C4D_PATH_PREFS), C4D_SETTINGS_FILE)


def c4d_artist_name(ask=True):
    import c4d
    path = _c4d_settings_path()
    settings = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            settings = json.load(f)
    except Exception:
        pass
    name = clean_name(settings.get(C4D_ARTIST_KEY, ""))
    if not name and ask and _ask_once():
        typed = c4d.gui.InputDialog("Your name (First Last) - it's logged on the projects you work on:", "")
        name = clean_name(typed)
        if name:
            settings[C4D_ARTIST_KEY] = name
            try:
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(settings, f, indent=4)
            except Exception:
                pass
    return name


def log_from_c4d(doc, tool):
    try:
        if doc is None:
            return False
        folder = doc.GetDocumentPath()
        path = os.path.join(folder, doc.GetDocumentName()) if folder else ""
        if not job_code(path):
            return False

        def report(message):
            print("%s: %s" % (tool, message))
        return log_artist(path, c4d_artist_name(), "Cinema 4D", tool, report)
    except Exception as e:
        print("%s: project log skipped (%s)" % (tool, e))
        return False
