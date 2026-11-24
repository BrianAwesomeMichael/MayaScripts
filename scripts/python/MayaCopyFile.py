import maya.cmds as cmds
import os
import sys
import stat
import shutil
import time




_WINDOWS = os.name == 'nt'
posix = nt = None
if os.name == 'posix':
    import posix
elif _WINDOWS:
    import nt


COPY_BUFSIZE = 1024 * 1024 if _WINDOWS else 64 * 1024
_USE_CP_SENDFILE = hasattr(os, "sendfile") and sys.platform.startswith("linux")
_HAS_FCOPYFILE = posix and hasattr(posix, "_fcopyfile")  # macOS
###########FOLLOWING COPIED FROM PYTHON 3 SHUTIL AND OVERRIDEDED#######################

def copyfileobj(fsrc, fdst, file_size,pmin,pmax, length=0):
    if sys.version_info>(3,0):
        try:
            # check for optimisation opportunity
            if "b" in fsrc.mode and "b" in fdst.mode and fsrc.readinto:
                return _copyfileobj_readinto(fsrc, fdst,file_size,pmin,pmax,  length)
        except AttributeError:
            # one or both file objects do not support a .mode or .readinto attribute
            pass

        if not length:
            length = COPY_BUFSIZE

        fsrc_read = fsrc.read
        fdst_write = fdst.write

        copied = 0
        while True:
            buf = fsrc_read(length)
            if not buf:
                break
            fdst_write(buf)
            copied += len(buf)
            if progress(copied,file_size,pmin,pmax):#This checks if user decided to cancel copying
                return False
    else:
        ###force the length in py2
        length=16*1024

        """copy data from file-like object fsrc to file-like object fdst"""
        copied = 0
        while 1:
            buf = fsrc.read(length)
            if not buf:
                break
            fdst.write(buf)
            copied += len(buf) 
            
            if progress(copied,file_size,pmin,pmax):#This checks if user decided to cancel copying
                return False   
    
    return True

# differs from shutil.COPY_BUFSIZE on platforms != Windows
READINTO_BUFSIZE = 1024 * 1024

def _copyfileobj_readinto(fsrc, fdst,file_size,pmin,pmax, length=0):
    """readinto()/memoryview() based variant of copyfileobj().
    *fsrc* must support readinto() method and both files must be
    open in binary mode.
    """
    fsrc_readinto = fsrc.readinto
    fdst_write = fdst.write

    if not length:
        try:
            file_size = os.stat(fsrc.fileno()).st_size
        except OSError:
            file_size = READINTO_BUFSIZE
        length = min(file_size, READINTO_BUFSIZE)

    copied = 0
    with memoryview(bytearray(length)) as mv:
        while True:
            n = fsrc_readinto(mv)
            if not n:
                break
            elif n < length:
                with mv[:n] as smv:
                    fdst.write(smv)
            else:
                fdst_write(mv)
            copied += n
            if progress(copied,file_size,pmin,pmax):#This checks if user decided to cancel copying
                return False
    
    return True


def _stat(fn):
    return fn.stat() if isinstance(fn, os.DirEntry) else os.stat(fn)
        

def copyfile(src, dst, pmin,pmax,follow_symlinks=True):
    success = False
    if sys.version_info>(3,0):
        """Copy data from src to dst in the most efficient way possible.
        If follow_symlinks is not set and src is a symbolic link, a new
        symlink will be created instead of copying the file it points to.
        """
        ##sys.audit("shutil.copyfile", src, dst)

        if shutil._samefile(src, dst):
            raise shutil.SameFileError("{!r} and {!r} are the same file".format(src, dst))

        file_size = 0
        for i, fn in enumerate([src, dst]):
            try:
                st = _stat(fn)
            except OSError:
                # File most likely does not exist
                pass
            else:
                # XXX What about other special files? (sockets, devices...)
                if stat.S_ISFIFO(st.st_mode):
                    fn = fn.path if isinstance(fn, os.DirEntry) else fn
                    raise shutil.SpecialFileError("`%s` is a named pipe" % fn)
                if _WINDOWS and i == 0:
                    file_size = st.st_size

        if not follow_symlinks and shutil._islink(src):
            os.symlink(os.readlink(src), dst)
        else:
            with open(src, 'rb') as fsrc, open(dst, 'wb') as fdst:
                # macOS
                if _HAS_FCOPYFILE:
                    try:
                        shutil._fastcopy_fcopyfile(fsrc, fdst, shutil.posix._COPYFILE_DATA)
                        return dst
                    except shutil._GiveupOnFastCopy:
                        pass
                # Linux
                elif _USE_CP_SENDFILE:
                    try:
                        shutil._fastcopy_sendfile(fsrc, fdst)
                        return dst
                    except shutil._GiveupOnFastCopy:
                        pass
                # Windows, see:
                # https://github.com/python/cpython/pull/7160#discussion_r195405230
                elif _WINDOWS and file_size > 0:
                    success = _copyfileobj_readinto(fsrc, fdst,file_size,pmin,pmax, min(file_size, COPY_BUFSIZE))
                    

                success = copyfileobj(fsrc, fdst,file_size,pmin,pmax )

            fsrc.close()
            fdst.close()
    else:
        """Copy data from src to dst"""
        if shutil._samefile(src, dst):
            raise shutil.SameFileError("{!r} and {!r} are the same file".format(src, dst))

        for fn in [src, dst]:
            try:
                st = os.stat(fn)
            except OSError:
                # File most likely does not exist
                pass
            else:
                # XXX What about other special files? (sockets, devices...)
                if stat.S_ISFIFO(st.st_mode):
                    raise SpecialFileError("`%s` is a named pipe" % fn)

        file_size = os.path.getsize(src)
        with open(src, 'rb') as fsrc:
            with open(dst, 'wb') as fdst:
                success = copyfileobj(fsrc, fdst, file_size,pmin,pmax)

        try:
            fsrc.close()
            fdst.close()
        except:
            print ("yeap failed.")
            pass
    
    if success:
        return dst
    else:
        #dest file is corrupt or not finished.
        try:
            os.unlink(dst)
        except:
            pass
        return ""


def copymode(src, dst, follow_symlinks=True):
    if sys.version_info>(3,0):
        """Copy mode bits from src to dst.
        If follow_symlinks is not set, symlinks aren't followed if and only
        if both `src` and `dst` are symlinks.  If `lchmod` isn't available
        (e.g. Linux) this method does nothing.
        """
        sys.audit("shutil.copymode", src, dst)

        if not follow_symlinks and shutil._islink(src) and os.path.islink(dst):
            if hasattr(os, 'lchmod'):
                stat_func, chmod_func = os.lstat, os.lchmod
            else:
                return
        else:
            stat_func, chmod_func = _stat, os.chmod

        st = stat_func(src)
        chmod_func(dst, stat.S_IMODE(st.st_mode))
    else:
        """Copy mode bits from src to dst"""
        if hasattr(os, 'chmod'):
            st = os.stat(src)
            mode = stat.S_IMODE(st.st_mode)
            os.chmod(dst, mode)  


#### MOVE''''  -- I found a way to shorten and clean this up below, but I never wanted to completely remove this method - to much of a scardy cat. meow.
'''def MayaMoveFile(src, dst,copyTitle="Copying File",fileShort="",editProgress=False,follow_symlinks=True):
    if sys.version_info>(3,0):
        sys.audit("shutil.move", src, dst)
        real_dst = dst
        if os.path.isdir(dst):
            if shutil._samefile(src, dst):
                # We might be on a case insensitive filesystem,
                # perform the rename anyway.
                os.rename(src, dst)
                return

            real_dst = os.path.join(dst, shutil._basename(src))
            if os.path.exists(real_dst):
                raise shutil.Error("Destination path '%s' already exists" % real_dst)
        try:
            os.rename(src, real_dst)
        except OSError:
            if os.path.islink(src):
                linkto = os.readlink(src)
                os.symlink(linkto, real_dst)
                os.unlink(src)
            elif os.path.isdir(src):
                print ("Maya file copy does not support directories at the moment.")
                if shutil._destinsrc(src, dst):
                    raise shutil.Error("Cannot move a directory '%s' into itself"
                                " '%s'." % (src, dst))
                shutil.copytree(src, real_dst, copy_function=MayaCopyFile,
                        symlinks=True)
                shutil.rmtree(src)
            else:
                MayaCopyFile(src, real_dst,copyTitle,fileShort,editProgress)
                os.unlink(src)
    else:
        real_dst = dst
        if os.path.isdir(dst):
            if _samefile(src, dst):
                # We might be on a case insensitive filesystem,
                # perform the rename anyway.
                os.rename(src, dst)
                return
            real_dst = os.path.join(dst, _basename(src))
            if os.path.exists(real_dst):
                raise Error, "Destination path '%s' already exists" % real_dst
        try:
            os.rename(src, real_dst)
        except OSError:
            if os.path.isdir(src):
                print ("Maya file copy does not support directories at the moment.")
                if _destinsrc(src, dst):
                    raise Error, "Cannot move a directory '%s' into itself '%s'." % (src, dst)
                copytree(src, real_dst, symlinks=True)
                rmtree(src)
            else:
                MayaCopyFile(src, real_dst,copyTitle,fileShort,editProgress)
                os.unlink(src)
'''

##########MAYA IMPLEMENTATION###############
###USE ONLY MayaMoveFile or MayaCopyFile to call functions###########

def progress(bytescopied,filesize,pmin=0,pmax=100):
    step = float(pmax)-float(pmin)
    amount = float(bytescopied)/float(filesize)
    amount = pmin+(amount*step)

    if amount > pmax: #because py2 
        amount = pmax

    cmds.progressWindow(e=True,progress=amount )

    cmds.refresh(f=True)
    if cmds.progressWindow(q=True, isCancelled=True):
        return True
    
    return False

# Should be self explainatory but I will explain a bit below
# Move file or copy file should be close to the same thing, in fact Move file uses copy file if it needs to move to a different drive before removing the file.
# Source File location , Destination of file, Copy Title is the title of the progressbar, File Short is a shorttened name without full path to show on progress bar, 
# edit progress allows you to edit the progress bar with the following arguments, progress min incase you dont want it to start at 0, progress max incase you dont want to end at 100 (useful for lists of files), Follow symbolic links is dirrived from Shutil. 
def MayaMoveFile(source,destination,copyTitle="Copying File",fileShort="",editProgress=False,pmin=0,pmax=100,follow_symlinks=True):
    try:
        os.rename(source,destination)
    except:
        success = MayaCopyFile(source,destination,copyTitle,fileShort,editProgress,pmin,pmax,follow_symlinks)
        if success != "":#dont remove if we have no destination file!!!
            try:
                os.unlink(source)
            except:
                #If maya is holding the file we need to use this.
                cmds.sysFile(source,delete=True)
    return destination

def MayaCopyFile(source,destination,copyTitle="Copying File",fileShort="",editProgress=False,pmin=0,pmax=100,follow_symlinks=True):
    #try:

    if fileShort == "":
        fileShort = source
        
    #create a progress bar
    if editProgress:
        cmds.progressWindow(e=True,title=copyTitle,status="Copying: "+ fileShort, isInterruptable=True  )
    else:
        cmds.progressWindow(title=copyTitle, progress=pmin,status="Copying: "+fileShort,max=pmax, isInterruptable=True )

    cmds.refresh(f=True)

    if os.path.isdir(destination):
        destination = os.path.join(destination, os.path.basename(source))

    newDest = copyfile(source, destination,pmin,pmax, follow_symlinks=follow_symlinks)
    
    if not editProgress:
        cmds.progressWindow(endProgress=1)

    return newDest




