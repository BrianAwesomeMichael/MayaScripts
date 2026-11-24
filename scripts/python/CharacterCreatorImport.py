import maya.cmds as cmds
import os
import shutil
import maya.mel as mel

#basicFilter = "*.fbx"
#filePath = cmds.fileDialog2(fileFilter=basicFilter, dialogStyle=1,fileMode=1,okCaption="Open")
#fileNodes = cmds.file(filePath[0],i=True,force=True,type="fbx",ignoreVersion=True,rdn=True,rnn=True,rpr="",options="v=0;",pr=True,shader=True)
#print fileNodes

def readyOpacityShader(mat):
    cmds.setAttr(mat + ".diffuse_color", 0, 0, 0, type="double3" )
    cmds.setAttr(mat + ".diffuse_weight", 0 )
    cmds.setAttr(mat + ".emission_weight", 1 )
    cmds.setAttr(mat + ".refl_color", 0, 0, 0, type="double3" )
    cmds.setAttr(mat + ".refl_weight", 0 )

def setMatteColorType(node):
    if ( node.lower().find("hair") != -1) :
        return [1,0,0]
    elif ( node.lower().find("body") != -1) :
        return [1,0,0]
    elif ( node.lower().find("eye") != -1) :
        return [0,0,0]
    elif ( node.lower().find("teeth") != -1) :
        return [0,0,1]
    elif ( node.lower().find("shirt") != -1) :
        return [0,1,0]    
    elif ( node.lower().find("sock") != -1) :
        return [0,1,0]
    elif ( node.lower().find("shoe") != -1) :
        return [0,1,0]
    elif ( node.lower().find("short") != -1) :
        return [0,0,1]
    elif ( node.lower().find("bermuda") != -1) :
        return [0,0,1]
    else:
        return [1,0,0]

def AddSwitchShaderToNetwork(materialBlenders):
    #Grab Materials
    AO_Surface = cmds.shadingNode("surfaceShader",name="AO_Default",asShader=True)
    AO_Texture = cmds.shadingNode("RedshiftAmbientOcclusion",name="rsAmbientOcclusion_Default",asTexture=True)
    cmds.connectAttr( AO_Texture + ".outColor" , AO_Surface + ".outColor" ,f=True)
    cmds.setAttr(AO_Texture + ".spread", 1 )
    cmds.setAttr(AO_Texture + ".maxDistance", 10 )
    cmds.setAttr(AO_Texture + ".reflective", 1 )
    RED = cmds.shadingNode("surfaceShader",name="Matte_Red",asShader=True)
    cmds.setAttr(RED + ".outColor", 1, 0, 0, type="double3" )
    BLUE = cmds.shadingNode("surfaceShader",name="Matte_Blue" ,asShader=True)
    cmds.setAttr(BLUE + ".outColor", 0, 0, 1, type="double3" )
    GREEN = cmds.shadingNode("surfaceShader",name="Matte_Green" ,asShader=True)
    cmds.setAttr(GREEN + ".outColor", 0, 1, 0, type="double3" )
    BLACK = cmds.shadingNode("surfaceShader",name="Matte_BlackHole" ,asShader=True)
    cmds.setAttr(BLACK + ".outColor", 0, 0, 0, type="double3" )
    cmds.setAttr(BLACK + ".outMatteOpacity", 0, 0, 0, type="double3" )

    for mat in materialBlenders:
        #mat = materialBlenders[0]#
        print ("\nWorking on : " + mat)

        shaderHistory = cmds.listHistory(mat,f=True,lv=1,pdo=True)
        shaderGroups = cmds.ls(shaderHistory,type="shadingEngine")
        shapes = cmds.listRelatives(shaderGroups,p=True)

        diffuseTexture = None
        opacityTexture = None
        switchShader = cmds.shadingNode("RedshiftShaderSwitch",name="shaderSwitch"+ shapes[0],asShader=True)
        
        history = cmds.listHistory(mat)
        for his in history:
            if cmds.nodeType(his) == "file":
                textureNode = cmds.getAttr(his + ".fileTextureName")
                if textureNode.lower().find("diffuse") != -1:
                    diffuseTexture = his
                if textureNode.lower().find("opacity") != -1:
                    opacityTexture = his
                
        print ("\n\tDiffuse : " + str(diffuseTexture) + " Opacity : " +  str(opacityTexture))
        if diffuseTexture != None:
            if opacityTexture != None:
                flatShader = cmds.shadingNode("RedshiftMaterial",name="flatShader" + shapes[0],asShader=True)
                readyOpacityShader(flatShader)
                tmpAO = cmds.shadingNode("RedshiftMaterial",name="AO" + shapes[0],asShader=True)
                readyOpacityShader(tmpAO)
                tmpColor = cmds.shadingNode("RedshiftMaterial",name="Matte_Pass" + shapes[0],asShader=True)
                readyOpacityShader(tmpColor)
                
                #Connect it all up.
                for shade in shaderGroups:
                    cmds.connectAttr( switchShader + ".outColor" , shade + ".surfaceShader" ,f=True)
                    
                cmds.connectAttr( mat + ".outColor" , switchShader + ".shader0" ,f=True)
                cmds.connectAttr( flatShader + ".outColor" , switchShader + ".shader1" ,f=True)
                cmds.connectAttr( tmpAO + ".outColor" , switchShader + ".shader2" ,f=True)
                cmds.connectAttr( tmpColor + ".outColor" , switchShader + ".shader3" ,f=True)
                
                #flatshader
                #cmds.connectAttr( diffuseTexture + ".outColor" , flatShader + ".emission_color" ,f=True)
                cmds.connectAttr( opacityTexture + ".outColor" , flatShader + ".opacity_color" ,f=True)
                
                #AO
                if ( shapes[0].lower().find("hair") != -1) :
                    cmds.setAttr(tmpAO + ".emission_color", 1, 1, 1, type="double3" )
                else:
                    cmds.connectAttr( AO_Texture + ".outColor" , tmpAO + ".emission_color" ,f=True)
                cmds.connectAttr( opacityTexture + ".outColor" , tmpAO + ".opacity_color" ,f=True)
                
                #Matte
                #cmds.connectAttr( AO_Texture + ".outColor" , flatShader + ".emission_color" ,f=True)
                matteColor = setMatteColorType(shapes[0])
                cmds.setAttr(tmpColor + ".emission_color", matteColor[0], matteColor[1], matteColor[2], type="double3" )
                cmds.connectAttr( opacityTexture + ".outColor" , tmpColor + ".opacity_color" ,f=True)
                
            else:
                flatShader = cmds.shadingNode("surfaceShader",name="flatShader" + shapes[0],asShader=True)
                
                matteColor = setMatteColorType(shapes[0])
                
                if matteColor[0] ==1:
                    tmpColor = RED
                elif matteColor[1] ==1:
                    tmpColor = GREEN
                elif matteColor[2] ==1:
                    tmpColor = BLUE
                else:
                    tmpColor = BLACK
                    
                #Connect it all up.
                for shade in shaderGroups:
                    cmds.connectAttr( switchShader + ".outColor" , shade + ".surfaceShader" ,f=True)
                    
                cmds.connectAttr( mat + ".outColor" , switchShader + ".shader0" ,f=True)
                cmds.connectAttr( flatShader + ".outColor" , switchShader + ".shader1" ,f=True)
                cmds.connectAttr( AO_Surface + ".outColor" , switchShader + ".shader2" ,f=True)
                cmds.connectAttr( tmpColor + ".outColor" , switchShader + ".shader3" ,f=True)
                
                #flatshader
                #cmds.connectAttr( diffuseTexture + ".outColor" , flatShader + ".outColor" ,f=True)
        else:
            print ("\n\t No textures on: " + shapes[0])
            flatShader = cmds.shadingNode("surfaceShader",name="flatShader" + shapes[0],asShader=True)
                
            matteColor = setMatteColorType(shapes[0])
            
            if matteColor[0] ==1:
                tmpColor = RED
            elif matteColor[1] ==1:
                tmpColor = GREEN
            elif matteColor[2] ==1:
                tmpColor = BLUE
            else:
                tmpColor = BLACK
                
            #Connect it all up.
            for shade in shaderGroups:
                cmds.connectAttr( switchShader + ".outColor" , shade + ".surfaceShader" ,f=True)
                
            cmds.connectAttr( mat + ".outColor" , switchShader + ".shader0" ,f=True)
            cmds.connectAttr( flatShader + ".outColor" , switchShader + ".shader1" ,f=True)
            cmds.connectAttr( AO_Surface + ".outColor" , switchShader + ".shader2" ,f=True)
            cmds.connectAttr( tmpColor + ".outColor" , switchShader + ".shader3" ,f=True)
            
            #flatshader
            cmds.setAttr(flatShader + ".outColor", 1, 1, 1, type="double3" )
            


def connectAllBlendShapes(obj,HeadController):
    history = cmds.listHistory(obj)
    blendshapes = cmds.ls( history, type = "blendShape")
    my_blendShape_names = cmds.listAttr( blendshapes[0] + ".w" , m=True )
    #print my_blendShape_names
    for name in my_blendShape_names:
        AddItemToController(HeadController,name,blendshapes[0],name)

def AddItemToController(controller,controlAttr,object,objectAttr,defaultValue=0):
    exists = cmds.attributeQuery(controlAttr,n=controller,ex=True)
    if not exists:
        cmds.addAttr(controller,ln=controlAttr,at='double',dv=defaultValue)
        cmds.setAttr( controller+"."+controlAttr , e=True,keyable=True,lock=False)
    cmds.connectAttr(controller+"."+controlAttr,object+"."+objectAttr,f=True)


def createController(obj,parent,name,baseRot,scale,lockFilter,positionConstrain=False):
    #obj="CC_Base_BoneRoot"
    #scale=20
    controller = cmds.circle(nr=baseRot, c=(0, 0, 0))
    cmds.makeIdentity( controller[0], apply=True, translate=True, rotate=True, scale=True )
    
    shapeNode = cmds.listRelatives("nurbsCircle1", type="shape")
    cmds.setAttr( shapeNode[0] + ".overrideEnabled", 1 )
    cmds.setAttr( shapeNode[0] + ".overrideRGBColors",1)
    rgb = ("R","G","B")
    color = (1,1,0)
    for channel, color in zip(rgb, color):
            cmds.setAttr( shapeNode[0] + ".overrideColor%s" %channel, color)

    cmds.setAttr( controller[0] + ".scaleX", scale )
    cmds.setAttr( controller[0] + ".scaleY", scale )
    cmds.setAttr( controller[0] + ".scaleZ", scale )
    
    cmds.parent ( controller[0] , obj)
    
    cmds.setAttr( controller[0] + ".translateX", 0 )
    cmds.setAttr( controller[0] + ".translateY", 0 )
    cmds.setAttr( controller[0] + ".translateZ", 0 )
    cmds.setAttr( controller[0] + ".rotateX", 0 )
    cmds.setAttr( controller[0] + ".rotateY", 0 )
    cmds.setAttr( controller[0] + ".rotateZ", 0 )
    
    if parent != "":
        cmds.parent( controller[0] , parent)
    else:
        cmds.parent( controller[0] , w=True)
    cmds.makeIdentity( controller[0], apply=True, translate=True, rotate=True, scale=True )
    
    cmds.orientConstraint( controller[0], obj , mo=True )
    
    if (lockFilter[0] == False ):
        cmds.pointConstraint( controller[0], obj , mo=True )
    
    cmds.setAttr( controller[0] + ".translateX", e=True,keyable=not lockFilter[0],lock= lockFilter[0])
    cmds.setAttr( controller[0] + ".translateY", e=True,keyable=not lockFilter[0],lock= lockFilter[0])
    cmds.setAttr( controller[0] + ".translateZ", e=True,keyable=not lockFilter[0],lock= lockFilter[0])
    if positionConstrain == True:
        cmds.pointConstraint( controller[0], obj , mo=True )
        pass

    cmds.setAttr( controller[0] + ".rotateX", e=True,keyable=not lockFilter[1],lock= lockFilter[1])
    cmds.setAttr( controller[0] + ".rotateY", e=True,keyable=not lockFilter[2],lock= lockFilter[2])
    cmds.setAttr( controller[0] + ".rotateZ", e=True,keyable=not lockFilter[3],lock= lockFilter[3])
    
    cmds.setAttr( controller[0] + ".scaleX", e=True,keyable=not lockFilter[4],lock= lockFilter[4])
    cmds.setAttr( controller[0] + ".scaleY", e=True,keyable=not lockFilter[4],lock= lockFilter[4])
    cmds.setAttr( controller[0] + ".scaleZ", e=True,keyable=not lockFilter[4],lock= lockFilter[4])
    
    NewName = cmds.rename(controller[0], name )
    return NewName

def RemoveBindKeyframes(obj):
    keyframes = []
    try:
    	keyframes += cmds.listConnections(obj,s=True, type="animCurveTU")
    except:
    	pass
    try:
    	keyframes += cmds.listConnections(obj,s=True, type="animCurveTL")
    except:
    	pass
    try:
    	keyframes += cmds.listConnections(obj,s=True, type="animCurveTA")
    except:
    	pass
    
    cmds.delete(keyframes)

def GetBaseName(obj,findName="cc_"):
    position = obj.lower().find(findName)
    name = obj[position+len(findName):]
    return name

def RigCharacterBones(obj):
    print ("\nProcessing Joints: " + obj )
    allBones = cmds.listRelatives(obj,allDescendents=True, type='joint')

    if allBones != None:
        allBones.append(obj)
        allBones.reverse()
        
        MainBone = ""
        rootBone = ""
        LArmBone = ""
        RArmBone = ""
        LLegBone = ""
        RLegBone = ""
        LHandBone = ""
        RHandBone = ""
        NeckBone = ""
        LUpperArm = ""
        LForearm = ""
        RUpperArm = ""
        RForearm = ""
        RThigh = ""
        RCalf = ""
        LThigh = ""
        LCalf = ""

        LPinky = ""
        LRing = ""
        LMid = ""
        LIndex = ""
        LThumb = ""
        
        RPinky = ""
        RRing = ""
        RMid = ""
        RIndex = ""
        RThumb = ""
        
        HeadController = ""
        
        for bone in allBones:
            #Remove keyframes
            RemoveBindKeyframes(bone)
            BoneType = GetBaseName(bone)
            
            if ( BoneType == "Base_BoneRoot" ):
                rootBone = createController(bone,rootBone,(BoneType+"_CTRL"),(0, 0, 1),40,[False,False,False,False,True])
                MainBone = rootBone
            elif ( BoneType == "Base_Hip" or
                BoneType == "Base_Spine01" or BoneType == "Base_Spine02" ):
                rootBone = createController(bone,rootBone,(BoneType+"_CTRL"),(0, 1, 0),30,[True,False,False,False,True])
                if BoneType == "Base_Hip" :
                    LLegBone = rootBone
                    RLegBone = rootBone
                if BoneType == "Base_Spine02" :
                    RArmBone = rootBone
                    LArmBone = rootBone
                    NeckBone = rootBone
            elif ( BoneType == "Base_L_Thigh" or 
                BoneType == "Base_L_Calf" or 
                BoneType == "Base_L_Foot" or 
                BoneType == "Base_L_ToeBase" ):
                LLegBone = createController(bone,LLegBone,(BoneType+"_CTRL"),(0, 1, 0),15,[True,False,False,False,True])
                if (BoneType == "Base_L_Thigh"):
                    LThigh = LLegBone
                if (BoneType == "Base_L_Calf"):
                    LCalf = LLegBone
            elif ( BoneType == "Base_L_ThighTwist02" ):
                createController(bone,LThigh,(BoneType+"_CTRL"),(0, 1, 0),15,[True,False,False,False,True])
            elif ( BoneType == "Base_L_CalfTwist02" ):
                createController(bone,LCalf,(BoneType+"_CTRL"),(0, 1, 0),15,[True,False,False,False,True])
            elif ( BoneType == "Base_R_Thigh" or 
                BoneType == "Base_R_Calf" or 
                BoneType == "Base_R_Foot" or
                BoneType == "Base_R_ToeBase" ):
                RLegBone = createController(bone,RLegBone,(BoneType+"_CTRL"),(0, 1, 0),15,[True,False,False,False,True])
                if (BoneType == "Base_R_Thigh"):
                    RThigh = RLegBone
                if (BoneType == "Base_R_Calf"):
                    RCalf = RLegBone
            elif ( BoneType == "Base_R_ThighTwist02" ):
                createController(bone,RThigh,(BoneType+"_CTRL"),(0, 1, 0),15,[True,False,False,False,True])
            elif ( BoneType == "Base_R_CalfTwist02" ):
                createController(bone,RCalf,(BoneType+"_CTRL"),(0, 1, 0),15,[True,False,False,False,True])
            elif ( BoneType == "Base_L_Clavicle" ):
                LArmBone = createController(bone,LArmBone,(BoneType+"_CTRL"),(0, 1, 0),15,[True,False,False,False,True])
            elif ( BoneType == "Base_R_Clavicle" ):
                RArmBone = createController(bone,RArmBone,(BoneType+"_CTRL"),(0, 1, 0),15,[True,False,False,False,True])
            elif ( BoneType == "Base_L_Clavicle" or 
                BoneType == "Base_L_Upperarm" or 
                BoneType == "Base_L_Forearm" or 
                BoneType == "Base_L_Hand" ):
                LArmBone = createController(bone,LArmBone,(BoneType+"_CTRL"),(0, 1, 0),7,[True,False,False,False,True])
                if (BoneType == "Base_L_Upperarm"):
                    LUpperArm = LArmBone
                if (BoneType == "Base_L_Forearm"):
                    LForearm = LArmBone
                if (BoneType == "Base_L_Hand"):
                    LHandBone = LArmBone
                    LPinky = LArmBone
                    LRing = LArmBone
                    LMid = LArmBone
                    LIndex = LArmBone
                    LThumb = LArmBone
            elif ( BoneType == "Base_L_UpperarmTwist02" ):
                createController(bone,LUpperArm,(BoneType+"_CTRL"),(0, 1, 0),7,[True,False,False,False,True])
            elif ( BoneType == "Base_L_ForearmTwist02" ):
                createController(bone,LForearm,(BoneType+"_CTRL"),(0, 1, 0),7,[True,False,False,False,True])
            elif ( BoneType == "Base_R_Clavicle" or 
                BoneType == "Base_R_Upperarm" or 
                BoneType == "Base_R_Forearm" or
                BoneType == "Base_R_Hand" ):
                RArmBone = createController(bone,RArmBone,(BoneType+"_CTRL"),(0, 1, 0),7,[True,False,False,False,True])
                if (BoneType == "Base_R_Upperarm"):
                    RUpperArm = RArmBone
                if (BoneType == "Base_R_Forearm"):
                    RForearm = RArmBone
                if (BoneType == "Base_R_Hand"):
                    RHandBone = RArmBone
                    RPinky = RArmBone
                    RRing = RArmBone
                    RMid = RArmBone
                    RIndex = RArmBone
                    RThumb = RArmBone
            elif ( BoneType == "Base_R_UpperarmTwist02" ):
                createController(bone,RUpperArm,(BoneType+"_CTRL"),(0, 1, 0),7,[True,False,False,False,True])
            elif ( BoneType == "Base_R_ForearmTwist02" ):
                createController(bone,RForearm,(BoneType+"_CTRL"),(0, 1, 0),7,[True,False,False,False,True])
            elif ( BoneType == "Base_L_Pinky1" or 
                BoneType == "Base_L_Pinky2" or 
                BoneType == "Base_L_Pinky3" ):
                LPinky = createController(bone,LPinky,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_L_Ring1" or 
                BoneType == "Base_L_Ring2" or 
                BoneType == "Base_L_Ring3" ):
                LRing = createController(bone,LRing,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_L_Mid1" or 
                BoneType == "Base_L_Mid2" or 
                BoneType == "Base_L_Mid3"  ):
                LMid = createController(bone,LMid,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_L_Index1" or 
                BoneType == "Base_L_Index2" or 
                BoneType == "Base_L_Index3"  ):
                LIndex = createController(bone,LIndex,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_L_Thumb1" or 
                BoneType == "Base_L_Thumb2" or 
                BoneType == "Base_L_Thumb3" ):
                LThumb = createController(bone,LThumb,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_R_Pinky1" or 
                BoneType == "Base_R_Pinky2" or 
                BoneType == "Base_R_Pinky3" ):
                RPinky = createController(bone,RPinky,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_R_Ring1" or 
                BoneType == "Base_R_Ring2" or 
                BoneType == "Base_R_Ring3" ):
                RRing = createController(bone,RRing,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_R_Mid1" or 
                BoneType == "Base_R_Mid2" or 
                BoneType == "Base_R_Mid3"  ):
                RMid = createController(bone,RMid,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_R_Index1" or 
                BoneType == "Base_R_Index2" or 
                BoneType == "Base_R_Index3"  ):
                RIndex = createController(bone,RIndex,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_R_Thumb1" or 
                BoneType == "Base_R_Thumb2" or 
                BoneType == "Base_R_Thumb3" ):
                RThumb = createController(bone,RThumb,(BoneType+"_CTRL"),(0, 1, 0),2,[True,False,False,False,True])
            elif ( BoneType == "Base_NeckTwist01" or 
                BoneType == "Base_NeckTwist02"  ):
                NeckBone = createController(bone,NeckBone,(BoneType+"_CTRL"),(0, 1, 0),7,[True,False,False,False,True])
            elif ( BoneType == "Base_Head" ):
                HeadController = createController(bone,NeckBone,(BoneType+"_CTRL"),(0, 1, 0),15,[True,False,False,False,True])
            elif ( BoneType == "Base_L_RibsTwist" or
                BoneType == "Base_R_RibsTwist" ):
                ribControl = createController(bone,NeckBone,(BoneType+"_CTRL"),(0, 1, 0),5,[False,False,False,False,True],True)
            elif ( BoneType == "Base_R_Eye" or
                BoneType == "Base_L_Eye" ):
                cmds.setAttr( bone + ".rotateX", 90 )
                cmds.setAttr( bone + ".rotateY", -90 )
                cmds.setAttr( bone + ".rotateZ", 90 )
                AddItemToController(HeadController,"EyeLeftRight",bone,"rotateY",-90)
                AddItemToController(HeadController,"EyeUpDown",bone,"rotateX",90)
            elif ( BoneType == "Base_JawRoot" ):
                cmds.setAttr( bone + ".rotateX", 0 )
                cmds.setAttr( bone + ".rotateY", 0 )
                cmds.setAttr( bone + ".rotateZ", 90 )
                AddItemToController(HeadController,"MouthLeftRight",bone,"rotateY",0)
                AddItemToController(HeadController,"MouthOpenClose",bone,"rotateZ",90)
            elif ( BoneType == "Base_Tongue01" or BoneType == "Base_Tongue02" ):
                cmds.setAttr( bone + ".rotateX", 0 )
                cmds.setAttr( bone + ".rotateY", 0 )
                cmds.setAttr( bone + ".rotateZ", 0 )
                AddItemToController(HeadController,"TongueLeftRight",bone,"rotateY",0)
                AddItemToController(HeadController,"TongueUpDown",bone,"rotateZ",0)
        return [MainBone,HeadController]
    else:
        print ("\nNot a joint.")
        return None

def copyAndUpdateFileToUdim(udim,name,baseName,texture):
    dest= cmds.workspace( q=True, fn=True) + "/SourceImages/" + name + "/"
    source= cmds.getAttr(texture+".fileTextureName")
    source = source.replace("\\","/")
    filename = source.split("/")
    filename = filename[len(filename)-1]
    filesplit = filename.split(".")
    ext = filesplit[len(filesplit)-1]
    fileSubNames = filesplit[0].split("_")
    type = fileSubNames[len(fileSubNames)-1]
    newFileName = baseName + "_" +fileSubNames[0] + "_" + fileSubNames[1] + "_" + type +"."+str(udim)+"."+ext
    if not os.path.exists(dest):
        os.makedirs(dest)
    print ("Copying " + source)
    print ("to: " + dest + newFileName)
    try:
        shutil.copy(source,dest + newFileName)
    except:
        print ("\nError Copying " + source)
    cmds.setAttr(texture+".fileTextureName" ,dest + newFileName , type="string")
    

def convertMaterialToRedshift(shape,name,baseName=""):
    #shape = cmds.ls(sl=True) #comment out when done. 
    hairName = GetBaseName(baseName,"_")
    shadingEngine = cmds.listConnections (shape, source=False, destination=True)
    udimNumber = 1001
    udimCounter = 1
    reuseNodes = True
    rsBump = ""
    rsDiffuse = ""
    rsOpacity = ""
    rsReflect = ""

    if hairName.lower() != "hair":
        #create shading network
        surfaceShader = cmds.shadingNode ( "surfaceShader", asShader=True)
        AO_Shader = cmds.shadingNode ( "RedshiftAmbientOcclusion", asUtility=True)
        MaterialBlender = cmds.shadingNode ( "RedshiftMaterialBlender", asShader=True)

        redshiftMaterial = cmds.shadingNode ( "RedshiftMaterial", asShader=True)
        redshiftMaterial = cmds.rename ( redshiftMaterial , "Redshift_" + baseName )
        cmds.setAttr(redshiftMaterial+".refl_roughness",0.6)
        cmds.setAttr(redshiftMaterial+".refl_fresnel_mode",2)
        cmds.setAttr(redshiftMaterial+".refl_metalness",0.05)
        cmds.setAttr(AO_Shader+".bright", 0, 0, 0, type="double3")
        cmds.setAttr(AO_Shader+".dark", 1, 1, 1, type="double3")

    if shadingEngine != None:
        for shading in shadingEngine:
            #shading = "CC_Base_BodySG"
            material = cmds.listConnections (shading, source=True, destination=False)
            
            if cmds.nodeType(material[0]) == 'phong':
                if hairName.lower() == "hair":
                    #New Shader plus reset UDIM for this.
                    surfaceShader = cmds.shadingNode ( "surfaceShader", asShader=True)
                    AO_Shader = cmds.shadingNode ( "RedshiftAmbientOcclusion", asUtility=True)
                    MaterialBlender = cmds.shadingNode ( "RedshiftMaterialBlender", asShader=True)
                    
                    redshiftMaterial = cmds.shadingNode ( "RedshiftMaterial", asShader=True)
                    redshiftMaterial = cmds.rename ( redshiftMaterial , "Redshift_" + shading )
                    cmds.setAttr(redshiftMaterial+".refl_roughness",0.6)
                    cmds.setAttr(redshiftMaterial+".refl_fresnel_mode",2)
                    cmds.setAttr(redshiftMaterial+".refl_metalness",0.05)
                    cmds.setAttr(AO_Shader+".bright", 0, 0, 0, type="double3")
                    cmds.setAttr(AO_Shader+".dark", 0, 0, 0, type="double3")
                    udimNumber = 1001
                
                if hairName.lower() =="teeth":
                    udimNumber = 1002
                    udimCounter = -1

                textures = cmds.listConnections (material[0], source=True, destination=False)
                cmds.connectAttr(redshiftMaterial+".outColor",MaterialBlender+".baseColor",force=True)

                cmds.connectAttr(surfaceShader+".outColor",MaterialBlender+".layerColor1",force=True)
                cmds.connectAttr(AO_Shader+".outColor",MaterialBlender+".blendColor1",force=True)
                cmds.connectAttr(MaterialBlender+".outColor",shading+".surfaceShader",force=True)

                if textures != None:
                    for tex in textures:
                        #tex="Std_Skin_Head_Diffuse" #u'Std_Skin_Head_Diffuse', u'bump2d2', u'Std_Eyelash_Opacity']
                        if cmds.nodeType(tex) == "bump2d":
                            bumpTex = cmds.listConnections (tex, source=True, destination=False)
                            copyAndUpdateFileToUdim(udimNumber,name,baseName,bumpTex[0])
                            if reuseNodes == True or rsBump == "":
                                rsBumpMap = cmds.shadingNode ( "RedshiftBumpMap", asUtility=True)
                                
                                cmds.setAttr(rsBumpMap+".inputType", 1)
                                #time to connect them all!
                                cmds.connectAttr(bumpTex[0]+".outColor",rsBumpMap+".input",force=True)
                                cmds.connectAttr(rsBumpMap+".out",redshiftMaterial+".bump_input",force=True)
                                rsBump = rsBumpMap
                                cmds.setAttr(bumpTex[0]+".uvTilingMode", 3)
                                #print cmds.nodeType(tex)
                                #print tex
                        elif cmds.nodeType(tex) == "file":
                            copyAndUpdateFileToUdim(udimNumber,name,baseName,tex)
                            #time to connect them all!
                            sourceConnection = cmds.listConnections (tex, source=False, destination=True,p=True)
                            for connect in sourceConnection:
                                attribute = connect.split(".")
                                if attribute[1] =="transparency":
                                    if reuseNodes == True or rsOpacity == "":
                                        cmds.connectAttr(tex+".outColor",redshiftMaterial+".opacity_color",force=True)
                                        rsOpacity = tex
                                        cmds.setAttr(tex+".uvTilingMode", 3)
                                        cmds.setAttr(tex+".defaultColor", 1, 1, 1, type="double3" )
                                if attribute[1] =="color":
                                    if reuseNodes == True or rsDiffuse == "":
                                        cmds.connectAttr(tex+".outColor",redshiftMaterial+".diffuse_color",force=True)
                                        rsDiffuse = tex
                                        cmds.setAttr(tex+".uvTilingMode", 3)
                                        cmds.setAttr(tex+".defaultColor", 0, 0, 0, type="double3" )
                                if attribute[1] =="specularColor":
                                    if reuseNodes == True or rsReflect == "":
                                        cmds.connectAttr(tex+".outColor",redshiftMaterial+".refl_color",force=True)
                                        rsReflect = tex
                                        cmds.setAttr(tex+".uvTilingMode", 3)
                                        cmds.setAttr(tex+".defaultColor", 0, 0, 0, type="double3" )
                                
                            #print cmds.nodeType(tex)
                            #print tex
                        
                udimNumber+=udimCounter

## BREAK SINCE I CANT GET FILE NODES IT SEEMS
def StartConversion():
    #Have the person select all of the objects we imported.
    result=cmds.promptDialog(title="Enter Name", message="Enter name of your character", button=['OK', 'Cancel'], defaultButton='OK',cancelButton='Cancel',dismissString='Cancel')
            
    if result == 'OK':
        CharacterName = cmds.promptDialog(query=True, text=True)
        
        objects = cmds.ls(sl=True)
        loc = "Scene|Anatomy"
        group = cmds.group(em=True, name=CharacterName)
        mainGroup = cmds.group(em=True, name="Main")
        rigGroup = cmds.group(em=True, name="Rig")
        blendGroup = cmds.group(em=True, name="Blendshapes")
        SkinBlends = cmds.group(em=True, name="Skin_Blendshapes",p=blendGroup)

        #first time through we rig up the bones and controllers
        HeadController = ""
        RootController = ""
        joints = ""

        for obj in objects:
            shapes = cmds.listRelatives(obj,s=True)
            
            if shapes == None:
                MainRig = RigCharacterBones(obj)
                if MainRig != None:
                    HeadController = MainRig[1]
                    RootController = MainRig[0]
        
        for obj in objects:
            shapes = cmds.listRelatives(obj,s=True)
            
            if shapes == None:
                cmds.parent(obj,rigGroup)
                joints= obj
            else:
                if cmds.attributeQuery("visibility", n=obj ,ex=True):
                    visible = cmds.getAttr(obj+'.visibility')
                    if visible:
                        baseName = GetBaseName(obj)
                        print (baseName)
                        found = False
                        if baseName == "Base_Body":
                            found = True                           
                            connectAllBlendShapes(obj,HeadController)
                            objShape = cmds.listRelatives(obj)
                            history = cmds.listHistory(objShape)

                            if cmds.nodeType(history[1]) == "skinCluster":
                                cmds.setAttr(history[1] + ".envelope" ,0)
                                if cmds.nodeType(history[3]) == "blendShape":
                                    cmds.blendShape( history[3], e=True, en=0)
                            
                            body1 = cmds.duplicate(obj , rr=True, n=obj+"_BaseDetail")
                            body2 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail1")
                            body3 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail2")
                            body4 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail3")
                            body5 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail4")
                            body6 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail5")
                            #body7 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail6")
                            #body8 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail7")
                            #body9 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail8")
                            #body0 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail9")

                            
                            if cmds.nodeType(history[3]) == "blendShape":
                                #if Morpher_CC_Base_Body
                                cmds.blendShape( history[3], e=True, en=0)
                                cmds.blendShape( history[3], e=True, t= ( obj,68,body1[0],1 ) )
                                cmds.blendShape( history[3], e=True, t= ( obj,69,body2[0],1 ) )
                                cmds.blendShape( history[3], e=True, t= ( obj,70,body3[0],1 ) )
                                cmds.blendShape( history[3], e=True, t= ( obj,71,body4[0],1 ) )
                                cmds.blendShape( history[3], e=True, t= ( obj,72,body5[0],1 ) )
                                cmds.blendShape( history[3], e=True, t= ( obj,73,body6[0],1 ) )
                                #cmds.blendShape( history[3], e=True, t= ( obj,74,body7[0],1 ) )
                                #cmds.blendShape( history[3], e=True, t= ( obj,75,body8[0],1 ) )
                                #cmds.blendShape( history[3], e=True, t= ( obj,76,body9[0],1 ) )
                                #cmds.blendShape( history[3], e=True, t= ( obj,77,body0[0],1 ) )
                                newGroup = cmds.group(body1,body2,body3,body4,body5,body6,body6,n=obj+"_Blendshapes",p=blendGroup)
                                cmds.setAttr(newGroup + ".visibility",0)
                            else:
                                #if Morpher_CC_Base_Body
                                cmds.blendShape(body1,body2,body3,body4,body5,body6,body6,obj,foc=True,name="BodyIndiviualBlends")
                                newGroup = cmds.group(body1,body2,body3,body4,body5,body6,body6,n=obj+"_Blendshapes",p=blendGroup)
                                cmds.setAttr(newGroup + ".visibility",0)

                            if cmds.nodeType(history[1]) == "skinCluster":
                                cmds.setAttr(history[1] + ".envelope" ,1)
                                if cmds.nodeType(history[3]) == "blendShape":
                                    cmds.blendShape( history[3], e=True, en=1)

                        if obj == "Ankle_socks" and joints != "":
                            found = True
                            cmds.delete(obj,ch=True)
                            cmds.skinCluster(joints,obj,bm=2,mi=5,wd=0,nw=1,hmf=.68,rui=True)

                            LeftShoe = cmds.duplicate(obj , rr=True, n=obj+"_BaseDetail")
                            detail1 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail1")
                            detail2 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail2")
                            detail3 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail3")
                            detail4 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail4")
                            detail5 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail5")
                            #detail6 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail6")
                            #detail7 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail7")
                            #detail8 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail8")
                            #detail9 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail9")

                            cmds.blendShape(LeftShoe,detail1,detail2,detail3,detail4,detail5,obj,foc=True,name="SockBlends")
                            newGroup = cmds.group(LeftShoe,detail1,detail2,detail3,detail4,detail5,n=obj+"_Blendshapes",p=blendGroup)
                            cmds.setAttr(newGroup + ".visibility",0)
                            

                        if obj == "Shirt_M_C" or obj == "shirt02" or obj == "shirt03":
                            found = True
                            obj = cmds.rename(obj,"shirt02")
                            shapes = cmds.listRelatives(obj,s=True)
                            objShape = cmds.listRelatives(obj)
                            history = cmds.listHistory(objShape)

                            if cmds.nodeType(history[1]) == "skinCluster":
                                cmds.setAttr(history[1] + ".envelope" ,0)

                            LeftShirt = cmds.duplicate(obj , rr=True, n="shirt02"+"BaseDetail")
                            detail1 = cmds.duplicate(obj , rr=True, n="shirt02"+"_PoseDetail1")
                            detail2 = cmds.duplicate(obj , rr=True, n="shirt02"+"_PoseDetail2")
                            detail3 = cmds.duplicate(obj , rr=True, n="shirt02"+"_PoseDetail3")
                            detail4 = cmds.duplicate(obj , rr=True, n="shirt02"+"_PoseDetail4")
                            detail5 = cmds.duplicate(obj , rr=True, n="shirt02"+"_PoseDetail5")
                            #detail6 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail6")
                            #detail7 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail7")
                            #detail8 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail8")
                            #detail9 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail9")

                            cmds.blendShape(LeftShirt,detail1,detail2,detail3,detail4,detail5,obj,foc=True,name="ShirtBlends")#
                            newGroup = cmds.group(LeftShirt,detail1,detail2,detail3,detail4,detail5,n=obj+"_Blendshapes",p=blendGroup)
                            cmds.setAttr(newGroup + ".visibility",0)
                            if cmds.nodeType(history[1]) == "skinCluster":
                                cmds.setAttr(history[1] + ".envelope" ,1)
                            

                        if obj == "Sport_Cycling_short" or obj == "Sport_Short_F_D" or obj == "Shorts_Out":
                            found = True
                            LeftShort = cmds.duplicate(obj , rr=True, n=obj+"_BaseDetail")
                            detail1 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail1")
                            detail2 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail2")
                            detail3 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail3")
                            detail4 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail4")
                            detail5 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail5")
                            #detail6 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail6")
                            #detail7 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail7")
                            #detail8 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail8")
                            #detail9 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail9")

                            cmds.blendShape(LeftShort,detail1,detail2,detail3,detail4,detail5,obj,foc=True,name="ShortsBlends")
                            newGroup = cmds.group(LeftShort,detail1,detail2,detail3,detail4,detail5,n=obj+"_Blendshapes",p=blendGroup)
                            cmds.setAttr(newGroup + ".visibility",0)
                        
                        if obj == "Sport_Shoes_M_A" or obj=="Sport_Shoes_F_D" :
                            found = True
                            LeftShoe = cmds.duplicate(obj , rr=True, n=obj+"_BaseDetail")
                            detail1 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail1")
                            detail2 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail2")
                            detail3 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail3")
                            detail4 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail4")
                            detail5 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail5")
                            #detail6 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail6")
                            #detail7 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail7")
                            #detail8 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail8")
                            #detail9 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail9")

                            cmds.blendShape(LeftShoe,detail1,detail2,detail3,detail4,detail5,obj,foc=True,name="ShoeBlends")
                            newGroup = cmds.group(LeftShoe,detail1,detail2,detail3,detail4,detail5,n=obj+"_Blendshapes",p=blendGroup)
                            cmds.setAttr(newGroup + ".visibility",0)

                        if obj == "RL_G6_Hair" or obj =="HFL_S2_M02" :
                            found = True
                            hair1 = cmds.duplicate(obj , rr=True, n=obj+"_BaseDetail")
                            detail1 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail1")
                            detail2 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail2")
                            detail3 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail3")
                            detail4 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail4")
                            detail5 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail5")
                            #detail6 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail6")
                            #detail7 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail7")
                            #detail8 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail8")
                            #detail9 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail9")

                            cmds.blendShape(hair1,detail1,detail2,detail3,detail4,detail5,obj,foc=True,name="HairBlends")
                            newGroup = cmds.group(hair1,detail1,detail2,detail3,detail4,detail5,n=obj+"_Blendshapes",p=blendGroup)
                            cmds.setAttr(newGroup + ".visibility",0)

                        if found == False :
                            found = True
                            hair1 = cmds.duplicate(obj , rr=True, n=obj+"_BaseDetail")
                            detail1 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail1")
                            detail2 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail2")
                            detail3 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail3")
                            detail4 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail4")
                            detail5 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail5")
                            #detail6 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail6")
                            #detail7 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail7")
                            #detail8 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail8")
                            #detail9 = cmds.duplicate(obj , rr=True, n=obj+"_PoseDetail9")

                            cmds.blendShape(hair1,detail1,detail2,detail3,detail4,detail5,obj,foc=True,name=obj+"Blends")
                            newGroup = cmds.group(hair1,detail1,detail2,detail3,detail4,detail5,n=obj+"_Blendshapes",p=blendGroup)
                            cmds.setAttr(newGroup + ".visibility",0)

                        convertMaterialToRedshift(shapes[0],CharacterName,obj)
                        cmds.parent(obj,mainGroup)
                    else:
                        cmds.parent(obj,SkinBlends)

        cmds.select(mainGroup)
        layer = cmds.createDisplayLayer(name="Body", number=1)
        cmds.setAttr("{}.displayType".format(layer), 2)
        cmds.select(rigGroup)
        layer = cmds.createDisplayLayer(name="Joints", number=2)
        cmds.setAttr("{}.displayType".format(layer), 2)
        cmds.select(blendGroup)
        layer = cmds.createDisplayLayer(name="Blends", number=3)
        cmds.setAttr("{}.displayType".format(layer), 2)
        cmds.select(RootController)
        cmds.createDisplayLayer(name="Controllers", number=4)
        cmds.parent(mainGroup,rigGroup,blendGroup,RootController,group)
        cmds.parent(group,loc)
        mel.eval("MLdeleteUnused;")

        #Fix Shaders
        #materialBlenders = cmds.ls(type="RedshiftMaterialBlender")
        #AddSwitchShaderToNetwork(materialBlenders)




###
#import CharacterCreatorImport as CCI
#reload(CCI)

#CCI.AddSwitchShaderToNetwork(cmds.ls(type="RedshiftMaterialBlender"))
###