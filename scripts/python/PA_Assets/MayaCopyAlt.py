import os, shutil
from PySide2 import QtWidgets, QtCore

sourceFile = "J:/objects.ma"
destFile = "R:/objects.ma"

def CopyWithProgress(sourceFile, destFile):
    # Check if the source file exists
    if not os.path.exists(sourceFile):
        print(f"Source file does not exist: {sourceFile}")
        return

    #File Size
    totalBytes = os.path.getsize(sourceFile)

    # Progress bar
    progressDialog = QtWidgets.QProgressDialog("Copying file...", "Cancel", 0, totalBytes)
    progressDialog.setWindowModality(QtCore.Qt.WindowModal)
    progressDialog.setWindowTitle("Copy Progress")
    
    # Open/Read/Write the files
    try:
        with open(sourceFile, 'rb') as sourceFile1, open(destFile, 'wb') as destFile1:
            bytesCopied = 0
            bufferSize = 1048576  #Set to 1MB by default
            while True:
                buffer = sourceFile1.read(bufferSize)
                if not buffer:
                    break
                destFile1.write(buffer)
                bytesCopied += len(buffer)
                progressDialog.setValue(bytesCopied)  # Update progress
                if progressDialog.wasCanceled():
                    break
                    
    except Exception as error:
        print(f"Error copying file: {error}")
    finally:
        progressDialog.close()

CopyWithProgress(sourceFile, destFile)