##Maya Imports
import maya.cmds as cmds
import maya.mel as mel
import os
import sys

### SETTINGS IMPORTS
if sys.version_info>(3,0):
    from PA_Assets import PA_Core
else:
    import PA_Core

##QT IMPORTS

## Additional imports
import json

optionVarPrefix = "PA_Option_"
artistName = ""
defaultAssetServerLoc = "http://192.168.1.201/Meditech/AddMayaInfoToDatabase.php"
defaultProjectServerLoc = "http://192.168.1.201/Meditech/AddMayaProjectInfoToDatabase.php"
defaultServerLocOn = 1 
defaultAssetLocation = os.path.realpath( os.path.dirname(os.path.abspath(__file__)) + "/../../" )
defaultNetworkFail = 1
defaultNetworkDrive = "Z:;V:;X:"
defaultGetJobNamePath = 1 
defaultJobNamePath = 1
defaultGetJobCodePath = 1 
defaultJobCodePath = 2
defaultJobCodeSeperator = 1 
defaultJobCodeSeperatorString = " - "
defaultJobCodeSeperatorPath = 0
defaultJobEncodeBase64 = 1 

##Other Settings

defaultCheckTex = 1
defaultBinMaterial = 1 
defaultRemoveBind = 1 
defaultExportSets = 1 
defaultLambert1Warn = 1 
defaultSubfolderTex = 1 
defaultRemoveUnknown = 1


def addorgetdefaultsettings ( asset , type , defaultValue ):
    objectName = optionVarPrefix + asset.objectName()

    if cmds.optionVar( exists=objectName ):
        return cmds.optionVar (q=objectName) 
    else:
        if type == "int":
            cmds.optionVar(iv=(objectName, defaultValue))
        elif type == "string":
            cmds.optionVar(sv=(objectName, defaultValue))
        return defaultValue

def setsettings ( asset , type , value ):
    objectName = optionVarPrefix + asset.objectName()
    if type == "int":
        cmds.optionVar(iv=(objectName, value))
    elif type == "string":
        cmds.optionVar(sv=(objectName, value))
    #Lets return the value so we can set it to another value if needed.
    return value

def updateV1JsonToV2 (data):
    newData = dict()

    if not 'id' in data:
        #This means there is no id, so it must be added to database.
        newData["id"] = ""

    newData["clientname"] = "" #V1 had no client name
    newData["asset_job_code"] = "" #V1 had no job code
    newData["asset_image"] = data["objectImage"]
    newData["asset_parent_id"] = "" #V1 had no parent id
    newData["asset_name"] = data["objectName"]
    newData["asset_type"] = data["category"]

    info = dict()
    info["assetModeled"] = data["assetModeled"]
    info["assetUV"] = data["assetUV"]
    info["assetTexture"] = data["assetTexture"]
    info["assetRigged"] = data["assetRigged"]
    info["assetShaded"] = data["assetShaded"]
    info["assetSimmed"] = data["assetSimmed"]

    newData["asset_information"] = convertKeyValueToString (info)

    newData["asset_file_size"] = "0"  #V1 had no file size
    newData["asset_description"] = data["assetsNotes"]
    newData["asset_artists"] = "" #V1 had no artists

    if (data['isOldFileVersion']=='Latest'):
        #This is sorta a hack... and not ideal, but whatevs'
        newData["asset_file_version"] = 100
    else:
        newData["asset_file_version"] = 0
    
    newData["asset_file_location"] = data["defaultProjectLoc"]
    newData["asset_file_name"] = data["orginalFile"]
    newData["asset_software"] = data["mayaVersion"]
    newData["asset_plugins"] = data["pluginsUsed"] 
    newData["asset_tags"] = data["assetsTags"]
    newData["asset_manager_version"] = PA_Core.currentManagerVersion
    return newData

def createInformationDictionary(data, key, value):
    data[key] = value
    return data

def convertStringToJson (data):
    return json.loads(data)

def convertJsonToString (data):
    return json.dumps(data)

def convertKeyValueToString (data):
    output = ""
    count = 0
    for key, value in data.items():
        if count != 0:
            output += ","
        count += 1
        output += key + ":" + str(value)
    return output

def convertKeyValueToDict(data):
    newData = dict()
    array = data.split(",")
    for x in array:
        keyValues = x.split(":")
        if (len(keyValues)!= 0):
            if ( keyValues[1].lower() == "false"):
                keyValues[1] = False
            elif ( keyValues[1].lower() == "true"):
                keyValues[1] = True

            newData[keyValues[0]] = keyValues[1]
    return newData