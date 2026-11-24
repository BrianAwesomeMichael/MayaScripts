from ntpath import realpath
import os
import maya.cmds as cmds

fullPath = os.environ["MEDITECH_PATH"] + '/assets'
melCommand = ''

def AddFilePathToMenu(parentMenu):
    fullPath=os.path.dirname(os.path.abspath(__file__)) + "/../../assets"
    fullPath = os.path.realpath(fullPath)
    
    f=[]
    lastPath = ''
    addedAtLeastOne = False

    if cmds.menu(parentMenu,ex=True):
        items = cmds.menu(parentMenu,q=True,ia=True)
        if items != None:
            for i in items:
                cmds.deleteUI(i)
        
    cmds.setParent(parentMenu,menu=True)

    command = 'import BM_CreateFolderMenu\nBM_CreateFolderMenu.AddFilePathToMenu( "' + parentMenu + '")'
    cmds.menuItem("RefreshMenus",l="Refresh Assets",c=command )
    cmds.menuItem(l="Assets",d=True)

    if os.path.exists(fullPath):
        for dirname, dirnames, filenames in os.walk(fullPath):
            pathName = dirname[len(fullPath):]
            needAParent = 0
            
            if pathName != '':
                ## check if we need a set parent.
                l = lastPath.split('\\')
                p = pathName.split('\\')
        
                if len(l) >= len(p):
                    #check where it is different to add a set parent.
                    for x in range(0,len(l)):
                        try:
                            if l[x] != p[x]:
                                needAParent = len(l)-x
                                break
                        except:
                            needAParent = len(l)-x
                            break
        
                    for x in range(0,needAParent):
                        cmds.setParent( '..', menu=True )
        
                lastPath = pathName
                #melCommand += 'menuItem -subMenu true -label "' + p[len(p)-1]+ '" -to true;'
                cmds.menuItem(subMenu=True,to=True,label=p[len(p)-1])
                addedAtLeastOne = True
            
            for f in filenames:
                realPath = os.path.realpath(dirname + "/" + f).replace("\\","/")
                
                command = 'print ("' + realPath+ '") ;cmds.file( "' + realPath + '", i=True )'
                #print command
        
                cmds.menuItem(label=f[:-3], c=command)
                #melCommand += 'menuItem -label "' + f[:-3] + '";'

        if addedAtLeastOne:
            #melCommand += 'setParent -menu ..;' #'menuItem -subMenu true -label "Meditech Assets" -to true' ;

            cmds.setParent( '..', menu=True )
    else:
        cmds.menuItem(label="Assets Path Not Found.")

    cmds.setParent(parentMenu,menu=True)
    cmds.setParent( '..', menu=True )
    return melCommand