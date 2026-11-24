import maya.cmds as cmds


class displacementObjects:
    def __init__(self, node, file, SG ):
        self.node=node
        self.file=file
        self.SG= SG

class replaceObjects:
    def __init__(self, node, rs ):
        self.node=node
        self.rsReplace=rs

def getOutputNodes(shader):
    return cmds.listConnections(shader,d=True,p=True)

def connectOutputNodes(rdMat,SGNodes,replace):
    if SGNodes != None:
        for SG in SGNodes:
            found=False
            for r in replace:
                if SG[:SG.find(".")] == r.node:
                    found=True
            if not found:
                cmds.connectAttr(rdMat+".outColor", SG ,f=True )

def getSGNode(shader):
    return cmds.listConnections(shader,d=True,type="shadingEngine")

def connectToSGNodes(rdMat,SGNodes):
    if SGNodes != None:
        for SG in SGNodes:
            cmds.connectAttr(rdMat+".outColor", SG+".surfaceShader",f=True )

def connectAttribute(redshift,vray,sg=None,maxInvert=0):
    source = cmds.listConnections(vray,s=True,p=True)
    if source != None:
        for s in source:
            cmds.connectAttr(s, redshift,f=True )
    else:
        #match values
        values=cmds.getAttr(vray)
        try:
            applyValue = float(values)
            if maxInvert != 0:
                cmds.setAttr(redshift,maxInvert-applyValue)
            else:
                cmds.setAttr(redshift,applyValue)

        except:
            try:
                cmds.setAttr(redshift,values[0][0],values[0][1],values[0][2],type="double3")
                if redshift[redshift.find(".")+1:] =="emission_color":
                    if values[0][0] != 0:
                        cmds.setAttr(redshift[redshift.find("."):]+ "emission_weight" , 1)
            except:
                print ("Could not set value:" + redshift + " " + vray)


def setReflectionType(rdMat,shader):
    isFresnel = cmds.getAttr(shader+".useFresnel")

    if isFresnel==1:
        cmds.setAttr(rdMat+ ".refl_ior" , cmds.getAttr(shader+".fresnelIOR") )
    else:
        cmds.setAttr(rdMat+ ".refl_fresnel_mode" , 2 )
        cmds.setAttr(rdMat+ ".refl_metalness" , 1 )
        cmds.setAttr(rdMat+ ".refl_reflectivity",1,1,1,type="double3")

    isGGX = cmds.getAttr(shader+".brdfType")

    if isGGX==3:
        cmds.setAttr(rdMat+ ".refl_brdf" , 1 )

def setBumpType(rdMat,shader,SGNodes):
    bumpType = cmds.getAttr(shader+".bumpMapType")

    #create a redshift bump material
    rsBump = cmds.shadingNode("RedshiftBumpMap",asUtility=True)

    #connect bumps
    connectAttribute(rsBump+'.input',shader+'.bumpMap')

    if bumpType==1: #tangent map
        cmds.setAttr(rsBump+ ".inputType" , 1 )
    if bumpType==2: #object map
        cmds.setAttr(rsBump+ ".inputType" , 2 )
    
    connectAttribute(rsBump+'.scale',shader+'.bumpMult')

    if SGNodes != None and len(SGNodes)!=0:
        try:
            for SG in SGNodes:
                cmds.connectAttr(rsBump+".out", SG+".rsBumpmapShader",f=True )
        except:
            #gotta connect it to the shader itself.
            cmds.connectAttr(rsBump+".out", rdMat+".bump_input",f=True )
    else:
        #gotta connect it to the shader itself.
        cmds.connectAttr(rsBump+".out", rdMat+".bump_input",f=True )

    
def setDisplacementMap(SGNodes,displace):
    rsDis = ""
    if SGNodes != None:
        for sg in SGNodes:
            for dis in displace:
                for dSG in dis.SG:
                    if dSG == sg:
                        if rsDis == "":
                            rsDis = cmds.shadingNode("RedshiftDisplacement",asUtility=True)
                            cmds.connectAttr(dis.file, rsDis +".texMap",f=True )

                        if rsDis != "":
                            cmds.connectAttr(rsDis +".out", sg +".displacementShader",f=True )


def convertToRedshift(delete=True):
    shaders = cmds.ls(sl=True,type='VRayMtl')
    shaders += cmds.ls(sl=True,type='VRayBlendMtl')
    shaders += cmds.ls(sl=True,type='VRayFastSSS2')
    shaders += cmds.ls(sl=True,type='VRayLightMtl')
    shaders += cmds.ls(sl=True,type='VRayMtl2Sided')
    shaders += cmds.ls(sl=True,type='VRaySkinMtl')
    shaders += cmds.ls(sl=True,type='VRaySwitchMtl')
    shaders += cmds.ls(sl=True,type='VRayDirt')
    shaders += cmds.ls(sl=True,type='VRayFresnel')

    if (len(shaders)== 0):
        shaders = cmds.ls(type='VRayMtl')
        shaders += cmds.ls(type='VRayBlendMtl')
        shaders += cmds.ls(type='VRayFastSSS2')
        shaders += cmds.ls(type='VRayLightMtl')
        shaders += cmds.ls(type='VRayMtl2Sided')
        shaders += cmds.ls(type='VRaySkinMtl')
        shaders += cmds.ls(type='VRaySwitchMtl1')
        shaders += cmds.ls(type='VRayDirt')
        shaders += cmds.ls(type='VRayFresnel')
        #shaders += cmds.ls(type='VRayFalloff')

    vrayDisplace = cmds.ls(type='VRayDisplacement')
    displace =[]
    for d in vrayDisplace:
        mySG = []
        shapes = cmds.listRelatives(d,s=True,fullPath=True)
        if shapes != None:
            for shape in shapes:
                files = cmds.listConnections(shape , type = 'shadingEngine')
                if files != None:
                    mySG += files

        if len(mySG) != 0:
            fileNode = cmds.listConnections(d + ".displacement" ,s=True, p=True)
            if fileNode != None:
                displace.append( displacementObjects(d,fileNode[0],mySG) )
        

    replace = []
    if (len(shaders)!= 0):
        #create a progress bar
        cmds.progressWindow(title="Converting Vray", progress=0,status="Converting: ",max=len(shaders), isInterruptable=True )
        count = 0

        for shader in shaders:
            #create a progress bar
            cmds.refresh(f=True)
            if cmds.progressWindow(q=True, isCancelled=True):
                break

            cmds.progressWindow(e=True,progress=count,status="Converting: "+ shader )

            type = cmds.nodeType(shader)
            rdMat = ""

            if type == 'VRayMtl':
                rdMat = cmds.shadingNode("RedshiftMaterial",asShader=True)
                SGNodes = getSGNode(shader)
                outputNodes = getOutputNodes(shader+'.outColor')
                connectOutputNodes(rdMat,outputNodes,replace)

                connectAttribute(rdMat+'.diffuse_color',shader+'.color')
                connectAttribute(rdMat+'.diffuse_weight',shader+'.diffuseColorAmount')
                connectAttribute(rdMat+'.opacity_color',shader+'.opacityMap')
                connectAttribute(rdMat+'.emission_color',shader+'.illumColor')
                connectAttribute(rdMat+'.refl_color',shader+'.reflectionColor')
                connectAttribute(rdMat+'.refl_weight',shader+'.reflectionColorAmount')
                connectAttribute(rdMat+'.refl_roughness',shader+'.reflectionGlossiness',maxInvert=1)
                connectAttribute(rdMat+'.refl_aniso',shader+'.anisotropy')
                connectAttribute(rdMat+'.refl_aniso_rotation',shader+'.anisotropyRotation')

                #Set refelction type
                setReflectionType(rdMat,shader)

                connectAttribute(rdMat+'.refr_color',shader+'.refractionColor')
                connectAttribute(rdMat+'.refr_weight',shader+'.refractionColorAmount')
                cmds.setAttr(rdMat+ ".refr_use_base_IOR" , 0 )
                connectAttribute(rdMat+'.refr_roughness',shader+'.refractionGlossiness',maxInvert=1)
                connectAttribute(rdMat+'.refr_ior',shader+'.refractionIOR')

                #update bump maps connection
                setBumpType(rdMat,shader,SGNodes)

                #check for Displacement Map updates.
                setDisplacementMap(SGNodes,displace)

            if type == 'VRayBlendMtl':
                rdMat = cmds.shadingNode("RedshiftMaterialBlender",asShader=True)
                SGNodes = getSGNode(shader)
                outputNodes = getOutputNodes(shader+'.outColor')
                connectOutputNodes(rdMat,outputNodes,replace)

                try:
                    connectAttribute(rdMat+'.baseColor',shader+'.base_material')
                    connectAttribute(rdMat+'.layerColor1',shader+'.coat_material_0')
                    connectAttribute(rdMat+'.blendColor1',shader+'.blend_amount_0')
                    connectAttribute(rdMat+'.layerColor2',shader+'.coat_material_1')
                    connectAttribute(rdMat+'.blendColor2',shader+'.blend_amount_1')
                    connectAttribute(rdMat+'.layerColor3',shader+'.coat_material_2')
                    connectAttribute(rdMat+'.blendColor3',shader+'.blend_amount_2')
                    connectAttribute(rdMat+'.layerColor4',shader+'.coat_material_3')
                    connectAttribute(rdMat+'.blendColor4',shader+'.blend_amount_3')
                    connectAttribute(rdMat+'.layerColor5',shader+'.coat_material_4')
                    connectAttribute(rdMat+'.blendColor5',shader+'.blend_amount_4')
                    connectAttribute(rdMat+'.layerColor6',shader+'.coat_material_5')
                    connectAttribute(rdMat+'.blendColor6',shader+'.blend_amount_5')
                except:
                    #vray 5 method
                    connectAttribute(rdMat+'.baseColor',shader+'.base_material')
                    try:
                        connectAttribute(rdMat+'.layerColor1',shader+'.coat_materials[0].coat_material')
                        connectAttribute(rdMat+'.blendColor1',shader+'.coat_materials[0].blend_amount')
                    except:
                        pass
                    try:
                        connectAttribute(rdMat+'.layerColor2',shader+'.coat_materials[1].coat_material')
                        connectAttribute(rdMat+'.blendColor2',shader+'.coat_materials[1].blend_amount')
                    except:
                        pass
                    try:
                        connectAttribute(rdMat+'.layerColor3',shader+'.coat_materials[2].coat_material')
                        connectAttribute(rdMat+'.blendColor3',shader+'.coat_materials[2].blend_amount')
                    except:
                        pass
                    try:
                        connectAttribute(rdMat+'.layerColor4',shader+'.coat_materials[3].coat_material')
                        connectAttribute(rdMat+'.blendColor4',shader+'.coat_materials[3].blend_amount')
                    except:
                        pass
                    try:
                        connectAttribute(rdMat+'.layerColor5',shader+'.coat_materials[4].coat_material')
                        connectAttribute(rdMat+'.blendColor5',shader+'.coat_materials[4].blend_amount')
                    except:
                        pass
                    try:
                        connectAttribute(rdMat+'.layerColor6',shader+'.coat_materials[5].coat_material')
                        connectAttribute(rdMat+'.blendColor6',shader+'.coat_materials[5].blend_amount')
                    except:
                        pass
                    try:
                        connectAttribute(rdMat+'.layerColor7',shader+'.coat_materials[6].coat_material')
                        connectAttribute(rdMat+'.blendColor7',shader+'.coat_materials[6].blend_amount')
                    except:
                        pass
                    try:
                        connectAttribute(rdMat+'.layerColor8',shader+'.coat_materials[7].coat_material')
                        connectAttribute(rdMat+'.blendColor8',shader+'.coat_materials[7].blend_amount')
                    except:
                        pass
                    try:
                        connectAttribute(rdMat+'.layerColor9',shader+'.coat_materials[8].coat_material')
                        connectAttribute(rdMat+'.blendColor9',shader+'.coat_materials[8].blend_amount')
                    except:
                        pass
                    #only can do 9 for redshift compatiblilty


                connectAttribute(rdMat+'.additiveMode1',shader+'.additive_mode')
                connectAttribute(rdMat+'.additiveMode2',shader+'.additive_mode')
                connectAttribute(rdMat+'.additiveMode3',shader+'.additive_mode')
                connectAttribute(rdMat+'.additiveMode4',shader+'.additive_mode')
                connectAttribute(rdMat+'.additiveMode5',shader+'.additive_mode')
                connectAttribute(rdMat+'.additiveMode6',shader+'.additive_mode')

                #check for Displacement Map updates.
                setDisplacementMap(SGNodes,displace)
                pass

            if type == 'VRayFastSSS2':
                rdMat = cmds.shadingNode("RedshiftSubSurfaceScatter",asShader=True)
                SGNodes = getSGNode(shader)
                outputNodes = getOutputNodes(shader+'.outColor')
                connectOutputNodes(rdMat,outputNodes,replace)

                connectAttribute(rdMat+'.scale',shader+'.scale')
                connectAttribute(rdMat+'.ior',shader+'.ior')
                connectAttribute(rdMat+'.diffuse_amount',shader+'.diffuseAmount')
                connectAttribute(rdMat+'.sub_surface_color',shader+'.subsurfaceColor')
                connectAttribute(rdMat+'.scatter_color',shader+'.scatterRadiusColor')
                connectAttribute(rdMat+'.scatter_radius',shader+'.scatterRadiusMult')
                connectAttribute(rdMat+'.refl_gloss',shader+'.glossiness')
                connectAttribute(rdMat+'.refl_color',shader+'.reflection')
                connectAttribute(rdMat+'.reflectivity',shader+'.reflectionAmount')

                #update bump maps connection
                setBumpType(rdMat,shader,SGNodes)

                #check for Displacement Map updates.
                setDisplacementMap(SGNodes,displace)
                pass

            if type == 'VRayLightMtl':
                rdMat = cmds.shadingNode("RedshiftIncandescent",asShader=True)
                SGNodes = getSGNode(shader)
                outputNodes = getOutputNodes(shader+'.outColor')
                connectOutputNodes(rdMat,outputNodes,replace)

                connectAttribute(rdMat+'.color',shader+'.color')
                connectAttribute(rdMat+'.temperature',shader+'.temperature')
                connectAttribute(rdMat+'.doublesided',shader+'.emitOnBackSide',maxInvert=1)

                #check for Displacement Map updates.
                setDisplacementMap(SGNodes,displace)
                pass

            if type == 'VRayMtl2Sided':
                rdMat = cmds.shadingNode("RedshiftRaySwitch",asShader=True)
                SGNodes = getSGNode(shader)
                outputNodes = getOutputNodes(shader+'.outColor')
                connectOutputNodes(rdMat,outputNodes,replace)

                connectAttribute(rdMat+'.cameraColor',shader+'.frontMaterial')
                connectAttribute(rdMat+'.cameraColorBack',shader+'.backMaterial')
                cmds.setAttr(rdMat+ ".cameraSwitchFrontBack" , 1 )

                #check for Displacement Map updates.
                setDisplacementMap(SGNodes,displace)
                pass

            if type == 'VRaySkinMtl':
                rdMat = cmds.shadingNode("RedshiftSkin",asShader=True)
                SGNodes = getSGNode(shader)
                outputNodes = getOutputNodes(shader+'.outColor')
                connectOutputNodes(rdMat,outputNodes,replace)

                connectAttribute(rdMat+'.overall_scale',shader+'.scale')
                connectAttribute(rdMat+'.diffuse_amount',shader+'.diffuseAmount')
                connectAttribute(rdMat+'.shallow_color',shader+'.shallowColor')
                connectAttribute(rdMat+'.mid_color',shader+'.mediumColor')
                connectAttribute(rdMat+'.deep_color',shader+'.deepColor')
                connectAttribute(rdMat+'.shallow_weight',shader+'.shallowAmount')
                connectAttribute(rdMat+'.shallow_radius',shader+'.shallowRadius')
                connectAttribute(rdMat+'.mid_weight',shader+'.mediumAmount')
                connectAttribute(rdMat+'.mid_radius',shader+'.mediumRadius')
                connectAttribute(rdMat+'.deep_weight',shader+'.deepAmount')
                connectAttribute(rdMat+'.deep_radius',shader+'.deepRadius')
                connectAttribute(rdMat+'.refl_color0',shader+'.primaryReflectonColor')
                connectAttribute(rdMat+'.refl_weight0',shader+'.primaryReflectionAmount')
                connectAttribute(rdMat+'.refl_color1',shader+'.secondaryReflectonColor')
                connectAttribute(rdMat+'.refl_weight1',shader+'.secondaryReflectionAmount')
                connectAttribute(rdMat+'.refl_gloss0',shader+'.primaryReflectionGlossiness')
                connectAttribute(rdMat+'.refl_gloss1',shader+'.secondaryReflectionGlossiness')
                connectAttribute(rdMat+'.refl_ior0',shader+'.primaryReflectionFresnelIor')
                connectAttribute(rdMat+'.refl_ior1',shader+'.secondaryReflectionFresnelIor')

                #update bump maps connection
                setBumpType(rdMat,shader,SGNodes)

                #check for Displacement Map updates.
                setDisplacementMap(SGNodes,displace)
                pass

            if type == 'VRaySwitchMtl1':
                rdMat = cmds.shadingNode("RedshiftShaderSwitch",asShader=True)
                SGNodes = getSGNode(shader)
                outputNodes = getOutputNodes(shader+'.outColor')
                connectOutputNodes(rdMat,outputNodes,replace)

                connectAttribute(rdMat+'.selector',shader+'.materialsSwitch')
                connectAttribute(rdMat+'.shader0',shader+'.material_0')
                connectAttribute(rdMat+'.shader1',shader+'.material_1')
                connectAttribute(rdMat+'.shader2',shader+'.material_2')
                connectAttribute(rdMat+'.shader3',shader+'.material_3')
                connectAttribute(rdMat+'.shader4',shader+'.material_4')
                connectAttribute(rdMat+'.shader5',shader+'.material_5')
                connectAttribute(rdMat+'.shader6',shader+'.material_6')
                connectAttribute(rdMat+'.shader7',shader+'.material_7')
                connectAttribute(rdMat+'.shader8',shader+'.material_8')
                connectAttribute(rdMat+'.shader9',shader+'.material_9')

                #update bump maps connection
                setBumpType(rdMat,shader,SGNodes)

                #check for Displacement Map updates.
                setDisplacementMap(SGNodes,displace)
                pass

            if type == 'VRayDirt':
                rdMat = cmds.shadingNode("RedshiftAmbientOcclusion",asUtility=True)
                SGNodes = getSGNode(shader)
                outputNodes = getOutputNodes(shader+'.outColor')
                connectOutputNodes(rdMat,outputNodes,replace)

                connectAttribute(rdMat+'.bright',shader+'.whiteColor')
                connectAttribute(rdMat+'.dark',shader+'.blackColor')
                connectAttribute(rdMat+'.spread',shader+'.radius')
                connectAttribute(rdMat+'.fallOff',shader+'.falloff')
                pass

                
            if type == 'VRayFresnel':
                rdMat = cmds.shadingNode("RedshiftFresnel",asUtility=True)
                SGNodes = getSGNode(shader)
                outputNodes = getOutputNodes(shader+'.outColor')
                connectOutputNodes(rdMat,outputNodes,replace)

                connectAttribute(rdMat+'.ior',shader+'.IOR')
                connectAttribute(rdMat+'.perp_color',shader+'.sideColor')
                connectAttribute(rdMat+'.facing_color',shader+'.frontColor')
                pass

            if rdMat != "":
                replace.append(replaceObjects(shader,rdMat))
            count+=1

    cmds.progressWindow(e=True,progress=len(shaders),status="Cleaning up Nodes")
    cmds.refresh(f=True)

    if delete:
        cmds.delete(shaders)

    cmds.progressWindow(endProgress=1)
