# import sys; sys.path.append("/path/to/files/")
# import iconsDesigner; reload(iconsDesigner)
# iconsDesigner.Gui()

import sys, os, tempfile
from copy import copy

try:
	import maya.cmds as mc
	import maya.cmds as mm
except:
	pass



class Element(object):

	'''This class is a storage container for displayDriver
	elements. Also, it provides set of tools that operate on
	the element's data.'''

# private
	__p = [] # list of point coordinates with no more than 90 values which translates to 45 2D or 30 3D points
	__c = [0.0, 0.0, 0.0] # color

# public
	a = 1.0 # alpha
	t = 1 # openGL draw type: 0 - GL_POLYGON, 1 - GL_LINE_LOOP, 2 - GL_LINES
	w = 1.0 # openGL line width
	slw = True # lines width scales with the icon
	aa = True # openGL anti-alias flag
	o = False # 2D outline elements can be swapped with 3D cube icon if the node they belong to is the first selected one in the scene
	is3D = False # 2D or 3D icon

# private
	def __addPointCoords(self, listCoords):

		for c in listCoords:
			if type(c) != float:
				raise TypeError('Point coordinates should be of type float.')

		for c in listCoords:
			if len(self.__p) == 90:
				raise ValueError('Maximum number of 90 point coordinates reached.')
			self.__p.append(c)

# public
	def addPoint(self, listCoords):

		'''Add point to the element. Input argument should
		be oftype list with 2 (for 2D element) or 3 (for 3D
		element) float values.'''

		if type(listCoords) != list:
			raise TypeError('Input argument should be of type list.')
		if self.is3D == False and len(listCoords) != 2:
			raise TypeError('Element is 2D, exactly 2 coordinates should be provided.')
		if self.is3D == True and len(listCoords) != 3:
			raise TypeError('Element is 3D, exactly 3 coordinates should be provided.')

		self.__addPointCoords(listCoords)

	def setPoints(self, listCoords):

		'''Replace the point coordinates of the element.
		Input argument should be of type list with float
		values.'''

		if type(listCoords) != list:
			raise TypeError('Input argument should be of type list.')

		self.__p = []
		self.__addPointCoords(listCoords)

	def getPointsFromCurve(self, sNode, bForce3DCoords=False):

		'''Replace the point coordinates of the element
		with CV coordinates of provided nurbsCurve shape
		node. First argument should be a nurbsCurve node
		node existing in the scene. By default the curve
		CVs are interpreted as 2D points (for 2D element)
		- only their XZ coordinates will be used. If the
		optional argument is set to True they will be used
		as 3D points for 3D element.'''

		if type(sNode) != str and type(sNode) != unicode:
			raise TypeError('Input argument should be of type string or unicode.')
		if mc.objExists(sNode) == False:
			raise ValueError('Object does not exist: '+sNode)
		if mc.nodeType(sNode) == "transform" or mc.nodeType(sNode) == "joint":
			listShapes = mc.listRelatives(sNode, pa=True, s=True, ni=True) or []
			if len(listShapes) > 0: sNode = listShapes[0]
		if mc.nodeType(sNode) != "nurbsCurve":
			raise TypeError('Node "'+sNode+'" should be of type "nurbsCurve".')

		self.__p = []
		listPnts = mc.ls(sNode+".cv[*]", fl=True) or []
		for sPnt in listPnts:
			listPos = mc.pointPosition(sPnt, w=True)
			if self.is3D == False and bForce3DCoords == False:
				self.__addPointCoords([listPos[0]*10, listPos[2]*10])
			else:
				self.__addPointCoords([listPos[0]*0.02, listPos[1]*0.02, listPos[2]*0.02])

	def convertToCurve(self):

		'''Create nurbsCurve shape node that represents
		the shape of the element. Returns the name of the
		newly created node.'''

		nPntCount = len(self.__p)
		if nPntCount == 0:
			raise ValueError("Element does not contain point coordinates.")
		listCV = []
		if self.is3D == False:
			for i in range(nPntCount/2):
				listCV.append((self.__p[i*2]*0.1, 0.0, self.__p[i*2+1]*0.1))
			listCV.append((self.__p[0]*0.1, 0.0, self.__p[1]*0.1))
		else:
			for i in range(nPntCount/3):
				listCV.append((self.__p[i*3]*50, self.__p[i*3+1]*50, self.__p[i*3+2]*50))

		return mc.curve(d=1, p=listCV)

	def getPoints(self, asString=False):

		'''Get the point coordinates of the element
		as list of floats. If the optional argument
		is set to True the values will be returned
		as single string.'''

		if asString == False:
			return self.__p
		else:
			sCoords = ""
			for c in self.__p: sCoords += str(c)+" "
			return sCoords.strip()

	def clearPoints(self):
		self.__p = []

	def setColor(self, r, g, b):

		if type(r) != float and type(r) != int:
			raise TypeError('First input argument should be of type float or integer.')
		if type(g) != float and type(g) != int:
			raise TypeError('Second input argument should be of type float or integer.')
		if type(b) != float and type(b) != int:
			raise TypeError('Third input argument should be of type float or integer.')

		self.__c = [float(r), float(g), float(b)]

	def getColor(self, asString=False):

		'''Return the color of the element as list of 3
		floats. If the optional argument is set to True
		the color values will be returned as string.'''

		if asString == False:
			return self.__c
		else:
			return str(self.__c[0])+" "+str(self.__c[1])+" "+str(self.__c[2])



class Icon(object):

# private
	__icon = []

# public
	def addElement(self, sName):

		if type(sName) != str and type(sName) != unicode:
			raise TypeError('Input argument should be of type string or unicode.')
		sName = str(sName.strip())
		if sName == "":
			raise ValueError('Input argument is empty string.')
		if sName in self.__icon[sName]: return

		self.__icon.append(sName)

	def getElements(self):
		return self.__icon

	def removeElement(self, sName):

		if type(sName) != str and type(sName) != unicode:
			raise TypeError('Input argument should be of type string or unicode.')
		sName = str(sName.strip())
		if sName == "":
			raise ValueError('Input argument is empty string.')
		if sName not in self.__icon.keys():
			raise ValueError('Element does not exist: '+sName)

		self.__icon.remove(sName)

	def setElements(self, listElementNames):

		if type(listElementNames) != list:
			raise TypeError('Input argument should be of type list.')
		for sName in listElementNames:
			if type(sName) != str and type(sName) != unicode:
				raise TypeError('All items of the provided list should be of type string or unicode.')

		self.__icon = listElementNames



class Core(object):

	'''This class is a storage container for element and
	icon definitions. Also, it provides set to tools to
	operate on them.'''

# private
	__elements = {}
	__icons = {}
	__file = ""

# public
	def load(self, sFilePath):

		'''Load file containing icon definitions. Input
		argument should provide path to valid config file.'''

		if type(sFilePath) != str and type(sFilePath) != unicode:
			raise TypeError('Input argument should be of type string or unicode.')
		if os.path.isfile(sFilePath) == False:
			raise IOError('File not found: '+sFilePath)

		oFile = open(sFilePath, "r")
		listLines = oFile.readlines()
		oFile.close()

		nCount = len(listLines)
		ii = 0
		for i in range(ii, nCount):
			sLine = listLines[i].strip()
			if sLine == "": continue
			if sLine[:2] == "//": continue
			if "<element>" in sLine:
				sElementName = listLines[i].replace("<element>", "").strip()
				if " " in sElementName or sElementName == "":
					print Warning("Line "+str(i+1)+": invalid element.")
					continue
				element = Element()
				for j in range(i+1, nCount):
					ii = j
					sLine = listLines[j].strip()
					if sLine == "": continue
					if "<icon>" in sLine or "<element>" in sLine:
						break
					if "<points>" in sLine:
						listCoords = []
						listBuffer = sLine.replace("<points>", "").strip().split(" ")
						if len(listBuffer) < 2:
							print Warning("Line "+str(j+1)+": invalid element.")
						else:
							for sBuffer in listBuffer:
								listCoords.append(float(sBuffer))
						element.setPoints(listCoords)
					elif "<color>" in sLine:
						listBuffer = sLine.replace("<color>", "").strip().split(" ")
						if len(listBuffer) != 3:
							print Warning("Line "+str(j+1)+": invalid element.")
						else:
							element.setColor(float(listBuffer[0]), float(listBuffer[1]), float(listBuffer[2]))
					elif "<alpha>" in sLine:
						listBuffer = sLine.replace("<alpha>", "").strip().split(" ")
						if len(listBuffer) != 1:
							print Warning("Line "+str(j+1)+": invalid element.")
						else:
							element.a = float(listBuffer[0])
					elif "<antialias>" in sLine:
						listBuffer = sLine.replace("<antialias>", "").strip().split(" ")
						if len(listBuffer) != 1:
							print Warning("Line "+str(j+1)+": invalid element.")
						else:
							if listBuffer[0] == "0": element.aa = False
							elif listBuffer[0] == "1": element.aa = True
							else: print Warning("Line "+str(j+1)+": invalid element.")
					elif "<width>" in sLine:
						listBuffer = sLine.replace("<width>", "").strip().split(" ")
						if len(listBuffer) != 1:
							print Warning("Line "+str(j+1)+": invalid element.")
						else:
							element.w = float(listBuffer[0])
					elif "<scalable_lines_width>" in sLine:
						listBuffer = sLine.replace("<scalable_lines_width>", "").strip().split(" ")
						if len(listBuffer) != 1:
							print Warning("Line "+str(j+1)+": invalid element.")
						else:
							if listBuffer[0] == "0": element.slw = False
							elif listBuffer[0] == "1": element.slw = True
							else: print Warning("Line "+str(j+1)+": invalid element.")
					elif "<type>" in sLine:
						listBuffer = sLine.replace("<type>", "").strip().split(" ")
						if len(listBuffer) != 1:
							print Warning("Line "+str(j+1)+": invalid element.")
						else:
							if listBuffer[0] == "0": element.t = 0
							elif listBuffer[0] == "1": element.t = 1
							elif listBuffer[0] == "2": element.t = 2
							else: print Warning("Line "+str(j+1)+": invalid element.")
					elif "<outline>" in sLine:
						listBuffer = sLine.replace("<outline>", "").strip().split(" ")
						if len(listBuffer) != 1:
							print Warning("Line "+str(j+1)+": invalid element.")
						else:
							if listBuffer[0] == "0": element.o = False
							elif listBuffer[0] == "1": element.o = True
							else: print Warning("Line "+str(j+1)+": invalid element.")
					elif "<is3D>" in sLine:
						listBuffer = sLine.replace("<is3D>", "").strip().split(" ")
						if len(listBuffer) != 1:
							print Warning("Line "+str(j+1)+": invalid element.")
						else:
							if listBuffer[0] == "0": element.is3D = False
							elif listBuffer[0] == "1": element.is3D = True
							else: print Warning("Line "+str(j+1)+": invalid element.")
				self.__elements[sElementName] = element

		nIconId = 0
		for i in range(0, nCount):
			sLine = listLines[i].strip()
			if sLine == "": continue
			if "<icon>" in sLine:
				listElementNames = []
				listBuffer = sLine.replace("<icon>", "").strip().split(" ")
				for sBuffer in listBuffer:
					if sBuffer == "": continue
					if sBuffer not in self.__elements.keys():
						print Warning("Line "+str(i+1)+": icon contains invalid element name: "+sBuffer)
					listElementNames.append(sBuffer)
				self.__icons[nIconId] = listElementNames
				nIconId += 1

		print("Loaded file: "+sFilePath)

	def save(self, sFilePath, bQuiet=False):

		'''Save data (element and icon definitions) to file.
		Input argument should provide writable location on disk.
		If optional argument is set to True no messages will
		be printed during execusion.'''

		if type(sFilePath) != str and type(sFilePath) != unicode:
			raise TypeError('Input argument should be of type string or unicode.')

		sTxt = "// elements\n"
		sTxt += "\n"
		sTxt += "// <points> each element contains no more than 45 2D or 30 3D points (90 float coordinate values)\n"
		sTxt += "// <color> 3 float values for R, G, B\n"
		sTxt += "// <alpha> 1 float value\n"
		sTxt += "// <antialias> 0 or 1\n"
		sTxt += "// <width> 1 float value - width of the element lines, ignored if <type> is set to 0 - GL_POLYGON\n"
		sTxt += "// <scalable_lines_width> line width scales with the icon (icon scale is property of the displayDriver node)\n"
		sTxt += "// <type> OpenGL primitive type, 0 - GL_POLYGON, 1 - GL_LINE_LOOP, 2 - GL_LINES\n"
		sTxt += "// <outline> 0 or 1, if 1 - element's color obeys Maya's selection color (usually bright green) when the icon is selected\n"
		sTxt += "// <is3D> 0 - 2D element, 1 - 3D element\n"
		sTxt += "\n"

		listElementNames = self.__elements.keys()
		for sName in listElementNames:
			element = self.__elements[sName]
			sTxt += "<element> "+sName+"\n"
			sTxt += "\t<points> "+element.getPoints(asString=True)+"\n"
			sTxt += "\t<color> "+element.getColor(asString=True)+"\n"
			sTxt += "\t<alpha> "+str(element.a)+"\n"
			sTxt += "\t<type> "+str(element.t)+"\n"
			sTxt += "\t<width> "+str(element.w)+"\n"
			sBuffer = ""
			if element.slw == True: sBuffer = "1"
			else: sBuffer = "0"
			sTxt += "\t<scalable_lines_width> "+sBuffer+"\n"
			if element.aa == True: sBuffer = "1"
			else: sBuffer = "0"
			sTxt += "\t<antialias> "+sBuffer+"\n"
			if element.o == True: sBuffer = "1"
			else: sBuffer = "0"
			sTxt += "\t<outline> "+sBuffer+"\n"
			if element.is3D == True: sBuffer = "1"
			else: sBuffer = "0"
			sTxt += "\t<is3D> "+sBuffer+"\n\n"

		sTxt += "// icons\n"
		sTxt += "\n"

		for k in self.__icons.keys():
			sTxt += "<icon>"
			for sName in self.__icons[k]:
				if sName not in listElementNames:
					raise ValueError("Icon ["+str(k)+"] contains invalid element name: "+sName)
				sTxt += " "+sName
			sTxt += "\n"

		oFile = open(sFilePath, "w")
		oFile.write(sTxt)
		oFile.close()

		if bQuiet == False:
			print("Result: "+sFilePath)

	def addElement(self, sName, element):

		'''Add new element. First argument is the name
		of the element. Second argument is instance of
		the Element class that contains the element's
		data.'''

		if type(sName) != str and type(sName) != unicode:
			raise TypeError('First argument should be of type string or unicode.')
		if element.__class__.__name__ != "Element":
			raise TypeError('Second argument should be of type Element.')

		if sName in self.__elements.keys():
			raise Warning('Element with name "'+sName+'" already exists.')

		self.__elements[sName] = element

	def addIcon(self, listElementNames):

		'''Add new icon. Input argument is list of
		element names.'''

		if type(listElementNames) != list:
			raise TypeError('Input argument should be of type list.')
		for sName in listElementNames:
			if type(sName) != str and type(sName) != unicode:
				raise TypeError('All items of the provided list should be of type string or unicode.')
			if sName not in self.__elements.keys():
				raise ValueError('Element with name "'+sName+'" does not exist.')

		nId = len(self.__icons.keys())
		self.__icons[nId] = listElementNames

	def setElement(self, sName, element):

		'''Replace existing element. First argument is the
		name of the element. Second argument is instance of
		the Element class that contains the element's data.'''

		if type(sName) != str and type(sName) != unicode:
			raise TypeError('First argument should be of type string or unicode.')
		if element.__class__.__name__ != "Element":
			raise TypeError('Second argument should be of type Element.')

		if sName not in self.__elements.keys():
			raise Warning('Element with name "'+sName+'" does not exist.')

		self.__elements[sName] = element

	def setIcon(self, nId, listElementNames):

		'''Replace existing icon. Input argument is list
		of element names.'''

		if type(nId) != int:
			raise TypeError('First argument should be of type integer.')
		if nId not in self.__icons.keys():
			raise ValueError('Icon with index "'+str(nId)+'" does not exist.')
		if type(listElementNames) != list:
			raise TypeError('Second argument should be of type list.')
		for sName in listElementNames:
			if type(sName) != str and type(sName) != unicode:
				raise TypeError('All items of the provided list should be of type string or unicode.')
			if sName not in self.__elements.keys():
				raise ValueError('Element with name "'+sName+'" does not exist.')

		self.__icons[nId] = listElementNames

	def getElements(self):

		'''Return the elements as dictionary, where
		keys are element names and values are instances
		of the Element class.'''

		return self.__elements

	def getIcons(self):

		'''Return the icons as dictionary, where
		keys are numerical indices and values are
		lists containing the names of the element
		members.'''

		return self.__icons

	def getElement(self, sName):

		'''Return instance of the Element class that
		contains the properties of element with name
		provided by the input argument.'''

		if type(sName) != str and type(sName) != unicode:
			raise TypeError('Input argument should be of type string or unicode.')
		if sName not in self.__elements.keys():
			raise ValueError('Element with name "'+sName+'" does not exist.')

		return self.__elements[sName]

	def getIcon(self, nId):

		'''Return list of element names for icon
		with index provided by the input argument.'''

		if type(nId) != int:
			raise TypeError('Input argument should be of type integer.')
		if nId not in self.__icons.keys():
			raise ValueError('Icon with index '+str(nId)+' does not exist.')

		return self.__icons[nId]

	def removeElement(self, sName):

		'''Delete element with name provided by the
		input argument.'''

		if type(sName) != str and type(sName) != unicode:
			raise TypeError('Input argument should be of type string or unicode.')
		if sName not in self.__elements.keys():
			raise ValueError('Element with name "'+sName+'" does not exist.')

		del self.__elements[sName]

	def removeIcon(self, nId):

		'''Delete icon with index provided by the input
		argument.'''

		if type(nId) != int:
			raise TypeError('Input argument should be of type integer.')
		if nId not in self.__icons.keys():
			raise ValueError('Icon with index '+str(nId)+' does not exist.')

		# ensure non-sparse icon indices
		dictIcons = self.__icons
		dictNewIcons = {}
		for k in dictIcons.keys():
			if k == nId: continue
			dictNewIcons[len(dictNewIcons.keys())] = dictIcons[k]
		self.__icons = dictNewIcons

	def numElements(self):
		return len(self.__elements.keys())

	def numIcons(self):
		return len(self.__icons.keys())

	def setElements(self, dictElements):

		'''Replace all elements. Input argument is a
		dictionary, where keys are element names
		and values are instances of the Element
		class containing the element properties.'''

		if type(dictElements) != dict:
			raise TypeError('Input argument should be of type dictionary.')
		for k, v in dictElements.iteritems():
			if type(k) != str:
				raise TypeError('All keys of the provided dictionary should be of type string.')
			if v.__class__.__name__ != "Element":
				raise TypeError('All values of the provided dictionary should be of type Element.')

		self.__elements = {}
		for k, v in dictElements.iteritems():
			self.__elements[k] = v

	def setIcons(self, dictIcons):

		'''Replace all icons. Input argument is a
		dictionary, where keys are numerical indices
		and values are list of element names.'''

		if type(dictIcons) != dict:
			raise TypeError('Input argument should be of type dictionary.')
		for k, v in dictIcons.iteritems():
			if type(k) != int:
				raise TypeError('All keys of the provided dictionary should be of type int.')
			if type(v) != list:
				raise TypeError('All values of the provided dictionary should be of type list.')

		self.__icons = {}
		for k, v in dictIcons.iteritems():
			self.__icons[k] = v



class Gui(object):

# private
	__core = Core()
	__element = None
	__isDataDirty = False
	__tempFilePath = None

	def __init__(self, force=False):

		if force == True:
			if mc.dockControl("dc_iconsDesigner_DISPDRV", ex=True) == True:
				mc.deleteUI("dc_iconsDesigner_DISPDRV")
			if mc.window("w_iconsDesigner_DISPDRV", ex=True) == True:
				mc.deleteUI("w_iconsDesigner_DISPDRV")

		if mc.dockControl("dc_iconsDesigner_DISPDRV", ex=True) == False:
			sFile = os.path.splitext(__file__)[0]+".ui"
			if os.path.isfile(sFile) == False: raise Exception("File not found: "+sFile)
			mc.loadUI(f=sFile)

			# connect signals
			mc.button("pb_selectFile_DISPDRV", e=True, c=self.__selectFile)
			mc.button("pb_loadFile_DISPDRV", e=True, c=self.__loadFile)
			mc.button("pb_saveFile_DISPDRV", e=True, c=self.__saveFile)
			mc.button("pb_createElement_DISPDRV", e=True, c=self.__createElement)
			mc.button("pb_updateElement_DISPDRV", e=True, c=self.__updateElement)
			mc.button("pb_renameElement_DISPDRV", e=True, c=self.__renameElement)
			mc.button("pb_deleteElement_DISPDRV", e=True, c=self.__deleteElement)
			mc.button("pb_copyElement_DISPDRV", e=True, c=self.__copyElement)
			mc.button("pb_pasteElement_DISPDRV", e=True, c=self.__pasteElement)
			mc.button("pb_elementToCurve_DISPDRV", e=True, c=self.__convertElementToCurve)
			mc.button("pb_getFromCurve_DISPDRV", e=True, c=self.__getPointsFromCurve)
			mc.optionMenu("om_elements_DISPDRV", e=True, cc=self.__refreshElementItems)
			mc.optionMenu("om_icons_DISPDRV", e=True, cc=self.__updateIconItems)
			mc.button("pb_add_DISPDRV", e=True, c=self.__addElementToIcon)
			mc.button("pb_createIcon_DISPDRV", e=True, c=self.__createIcon)
			mc.button("pb_updateIcon_DISPDRV", e=True, c=self.__updateIcon)
			mc.button("pb_deleteIcon_DISPDRV", e=True, c=self.__deleteIcon)
			mc.button("pb_iconToCurves_DISPDRV", e=True, c=self.__convertIconToCurves)
			mc.checkBox("cb_previewIcon_DISPDRV", e=True, cc=self.__previewIcon)

			# load file and update ui
			sFile = os.path.split(__file__)[0]+"/icons.cfg"
			if os.path.isfile(sFile) == True:
				mc.textField("le_file_DISPDRV", e=True, tx=sFile)
				self.__loadFile()

			sFile = os.path.splitext(__file__)[0]+".hlp"
			if os.path.isfile(sFile) == True:
				oFile = open(sFile, "r")
				sHelp = oFile.read()
				oFile.close()
				mc.text("t_help_DISPDRV", e=True, fn="fixedWidthFont", ww=True, l=sHelp)

			mc.dockControl("dc_iconsDesigner_DISPDRV", l="icons designer", con="w_iconsDesigner_DISPDRV", aa=["left", "right"], a="right", w=1)
			mc.dockControl("dc_iconsDesigner_DISPDRV", e=True, fl=True)
		else:
			mc.dockControl("dc_iconsDesigner_DISPDRV", e=True, vis=True)

	#
	# file
	#

	def __selectFile(self, *arg):

		sDir = os.path.split(__file__)[0]
		listFiles = mc.fileDialog2(ds=2, cap="icons config file", okc="ok", fm=0, dir=sDir, ff="icons config file (*.cfg)") or []
		if len(listFiles) > 0:
			mc.textField("le_file_DISPDRV", e=True, tx=listFiles[0])

	def __loadFile(self, *arg):

		# check for unsaved data
		if self.__isDataDirty == True:
			sResult = mc.confirmDialog(t="load file", m="Unsaved data will be lost.\nDo you want to proceed ?", b=["yes", "no"], db="no", cb="no", ds="no")
			if sResult == "no": return

		# load file
		sFilePath = mc.textField("le_file_DISPDRV", q=True, tx=True).strip()
		self.__core.load(sFilePath)

		# update ui
		self.__refreshElementList()
		self.__updateIconsList()

		self.__isDataDirty = False

	def __saveFile(self, *arg):

		# save file
		sFile = mc.textField("le_file_DISPDRV", q=True, tx=True).strip()
		sDir = os.path.split(sFile)[0]
		if os.path.isdir(sDir) == False:
			raise ValueError('The directory "'+sDir+'" is not valid.')
		if os.path.isfile(sFile) == True and arg[0] == False:
			sResult = mc.confirmDialog(t="save file", m=os.path.split(sFile)[1]+" already exists.\nDo you want to replace it ?", b=["yes", "no"], db="no", cb="no", ds="no")
			if sResult == "no": return
		self.__core.save(sFile)

		self.__isDataDirty = False

	#
	# elements
	#

	def __refreshElementList(self, *arg):

		try: mc.deleteUI(mc.optionMenu("om_elements_DISPDRV", q=True, ill=True))
		except: pass
		try: mc.deleteUI(mc.optionMenu("om_elements2_DISPDRV", q=True, ill=True))
		except: pass
		listElementNames = self.__core.getElements().keys()
		listElementNames.sort()
		for sElementName in listElementNames:
			mc.menuItem(l=sElementName, p="om_elements_DISPDRV")
			mc.menuItem(l=sElementName, p="om_elements2_DISPDRV")
		self.__refreshElementItems()
		self.__previewIcon()

	def __refreshElementItems(self, *arg):

		p = ""
		c = [1.0, 1.0 ,1.0]
		a = 1.0
		t = 0
		w = 1.0
		slw = False
		aa = False
		o = False
		is3D = False

		if mc.optionMenu("om_elements_DISPDRV", q=True, ni=True) > 0:
			sElementName = mc.optionMenu("om_elements_DISPDRV", q=True, v=True)
			element = self.__core.getElement(sElementName)
			p = element.getPoints(asString=True)
			c = element.getColor()
			a = element.a
			t = element.t
			w = element.w
			slw = element.slw
			aa = element.aa
			o = element.o
			is3D = element.is3D

		mc.textField("le_p_DISPDRV", e=True, tx=p)
		mc.textField("le_r_DISPDRV", e=True, tx=c[0])
		mc.textField("le_g_DISPDRV", e=True, tx=c[1])
		mc.textField("le_b_DISPDRV", e=True, tx=c[2])
		mc.textField("le_a_DISPDRV", e=True, tx=a)
		mc.optionMenu("cb_t_DISPDRV", e=True, sl=t+1)
		mc.textField("le_w_DISPDRV", e=True, tx=w)
		mc.checkBox("cb_slw_DISPDRV", e=True, v=slw)
		mc.checkBox("cb_aa_DISPDRV", e=True, v=aa)
		mc.checkBox("cb_o_DISPDRV", e=True, v=o)
		mc.checkBox("cb_is3D_DISPDRV", e=True, v=is3D)

	def __createElement(self, *arg):

		# create new element
		sResult = mc.promptDialog(t="create element", m="name:", b=["create", "cancel"], db="create", cb="cancel", ds="cancel")
		if sResult == "cancel": return
		sElementName = mc.promptDialog(q=True, tx=True).strip()
		self.__core.addElement(sElementName, Element())

		self.__isDataDirty = True
		self.__refreshElementList()

		# focus on it and update ui accordingly
		mc.optionMenu("om_elements_DISPDRV", e=True, v=sElementName)
		self.__refreshElementItems()

		if mc.checkBox("cb_autoSave_DISPDRV", q=True, v=True) == True:
			self.__saveFile(True)

	def __updateElement(self, *arg):

		if mc.optionMenu("om_elements_DISPDRV", q=True, ni=True) == 0: return
		sElementName = mc.optionMenu("om_elements_DISPDRV", q=True, v=True)

		c = []
		listCoords = mc.textField("le_p_DISPDRV", q=True, tx=True).strip().split(" ")
		for sCoord in listCoords:
			if sCoord == "": continue
			c.append(float(sCoord))

		r = float(mc.textField("le_r_DISPDRV", q=True, tx=True))
		g = float(mc.textField("le_g_DISPDRV", q=True, tx=True))
		b = float(mc.textField("le_b_DISPDRV", q=True, tx=True))
		a = float(mc.textField("le_a_DISPDRV", q=True, tx=True))

		t = None
		s = mc.optionMenu("cb_t_DISPDRV", q=True, v=True)
		if s == "polygon": t = 0
		elif s == "looped line": t = 1
		elif s == "line": t = 2
		else: raise ValueError('Invalid primitive type: '+s)

		w = float(mc.textField("le_w_DISPDRV", q=True, tx=True))
		slw = mc.checkBox("cb_slw_DISPDRV", q=True, v=True)
		aa = mc.checkBox("cb_aa_DISPDRV", q=True, v=True)
		o = mc.checkBox("cb_o_DISPDRV", q=True, v=True)
		is3D = mc.checkBox("cb_is3D_DISPDRV", q=True, v=True)

		element = self.__core.getElement(sElementName)
		element.setPoints(c)
		element.setColor(r, g, b)
		element.a = a
		element.t = t
		element.w = w
		element.slw = slw
		element.aa = aa
		element.o = o
		element.is3D = is3D
		self.__core.setElement(sElementName, element)

		self.__isDataDirty = True
		self.__previewIcon()

		if mc.checkBox("cb_autoSave_DISPDRV", q=True, v=True) == True:
			self.__saveFile(True)

	def __renameElement(self, *arg):

		# rename element
		if mc.optionMenu("om_elements_DISPDRV", q=True, ni=True) == 0: return
		sElementName = mc.optionMenu("om_elements_DISPDRV", q=True, v=True)
		sResult = mc.promptDialog(t="rename element", m="name:", tx=sElementName, b=["rename", "cancel"], db="rename", cb="cancel", ds="cancel")
		if sResult == "cancel": return
		sNewElementName = mc.promptDialog(q=True, tx=True).strip()
		if sNewElementName == sElementName: return
		if sNewElementName in self.__core.getElements().keys():
			raise ValueError('Element with name "'+sNewElementName+'" already exists.')
		element = self.__core.getElement(sElementName)
		self.__core.addElement(sNewElementName, element)
		self.__core.removeElement(sElementName)

		self.__isDataDirty = True
		self.__refreshElementList()

		# focus on it and update ui accordingly
		mc.optionMenu("om_elements_DISPDRV", e=True, v=sNewElementName)
		self.__refreshElementItems()

		# update icon members for new element name
		listIconIds = self.__core.getIcons().keys()
		for nId in listIconIds:
			listElementNames = self.__core.getIcon(nId)
			if sElementName not in listElementNames: continue
			for i in range(len(listElementNames)):
				if listElementNames[i] == sElementName:
					listElementNames[i] = sNewElementName
			self.__core.setIcon(nId, listElementNames)

		self.__updateIconsList()

		if mc.checkBox("cb_autoSave_DISPDRV", q=True, v=True) == True:
			self.__saveFile(True)

	def __deleteElement(self, *arg):

		if mc.optionMenu("om_elements_DISPDRV", q=True, ni=True) == 0: return
		sElementName = mc.optionMenu("om_elements_DISPDRV", q=True, v=True)

		# check if the element is member of any icon and
		# if so ask to update the icons data accordingly
		bIsMember = False
		for nId, listElementNames in self.__core.getIcons().iteritems():
			for sEN in listElementNames:
				if sEN == sElementName:
					bIsMember = True
					break
			if bIsMember == True: break
		if bIsMember == True:
			sResult = mc.confirmDialog(t="delete element", m='Element "'+sElementName+'" is member of one or more icons.\nIn order to delete the element its membership has to\nbe removed from the icons data.\nDo you want to proceed ?', b=["yes", "no"], db="yes", cb="no", ds="no")
			if sResult == "no": return
			# update icon members for deleted element
			dictNewIcons = {}
			for nId, listElementNames in self.__core.getIcons().iteritems():
				if sElementName not in listElementNames:
					dictNewIcons[len(dictNewIcons.keys())] = listElementNames
					continue
				listNewElementNames = []
				for sEN in listElementNames:
					if sEN == sElementName: continue
					listNewElementNames.append(sEN)
				if len(listNewElementNames) == 0: continue
				dictNewIcons[len(dictNewIcons.keys())] = listNewElementNames
			self.__core.setIcons(dictNewIcons)
			self.__updateIconsList()

		self.__core.removeElement(sElementName)

		self.__isDataDirty = True
		self.__refreshElementList()

		if mc.checkBox("cb_autoSave_DISPDRV", q=True, v=True) == True:
			self.__saveFile(True)

	def __copyElement(self, *arg):

		if mc.optionMenu("om_elements_DISPDRV", q=True, ni=True) == 0: return
		sElementName = mc.optionMenu("om_elements_DISPDRV", q=True, v=True)
		self.__element = copy(self.__core.getElement(sElementName))

	def __pasteElement(self, *arg):

		if self.__element == None:
			mm.warning("Clipboard is empty.")
			return
		if mc.optionMenu("om_elements_DISPDRV", q=True, ni=True) == 0: return
		sElementName = mc.optionMenu("om_elements_DISPDRV", q=True, v=True)
		self.__core.setElement(sElementName, self.__element)

		self.__isDataDirty = True
		self.__refreshElementItems()

	def __getPointsFromCurve(self, *arg):

		if mc.optionMenu("om_elements_DISPDRV", q=True, ni=True) == 0: return
		listNodes = mc.ls(sl=True) or []
		if len(listNodes) == 0:
			raise Exception('Nothing is selected. Select one nurbsCurve node.')
		sElementName = mc.optionMenu("om_elements_DISPDRV", q=True, v=True)
		element = Element()
		b = mc.checkBox("cb_is3D_DISPDRV", q=True, v=True)
		element.getPointsFromCurve(listNodes[0], bForce3DCoords=b)
		s = element.getPoints(asString=True)
		mc.textField("le_p_DISPDRV", e=True, tx=s)

	def __convertElementToCurve(self, *arg):

		if mc.optionMenu("om_elements_DISPDRV", q=True, ni=True) == 0: return
		sElementName = mc.optionMenu("om_elements_DISPDRV", q=True, v=True)
		sCurve = self.__core.getElement(sElementName).convertToCurve()
		mc.rename(sCurve, sElementName+"#")

	#
	# icons
	#

	def __updateIconsList(self):

		nCurrId = None
		sCurrIcon = None
		if mc.optionMenu("om_icons_DISPDRV", q=True, ni=True) > 0:
			nCurrId = int(mc.optionMenu("om_icons_DISPDRV", q=True, v=True).split(" ")[0].replace("[", "").replace("]", ""))
			mc.deleteUI(mc.optionMenu("om_icons_DISPDRV", q=True, ill=True))

		for nId in self.__core.getIcons().keys():
			sNames = ""
			for sElementName in self.__core.getIcon(nId):
				sNames += sElementName+" "
			sNames = sNames.strip()
			if len(sNames) > 60:
				sNames = sNames[:60]+" ..."
			mc.menuItem(l="["+str(nId)+"] "+sNames, p="om_icons_DISPDRV")
			if nId == nCurrId:
				sCurrIcon = "["+str(nId)+"] "+sNames
		if sCurrIcon != None:
			mc.optionMenu("om_icons_DISPDRV", e=True, v=sCurrIcon)
		self.__updateIconItems()

	def __updateIconItems(self, *arg):

		s = ""
		if mc.optionMenu("om_icons_DISPDRV", q=True, ni=True) > 0:
			nId = int(mc.optionMenu("om_icons_DISPDRV", q=True, v=True).split(" ")[0].replace("[", "").replace("]", ""))
			l = self.__core.getIcon(nId)
			s = " ".join(str(s) for s in l)
		mc.textField("le_iconElements_DISPDRV", e=True, tx=s)

		self.__previewIcon()

	def __addElementToIcon(self, *arg):

		if mc.optionMenu("om_elements2_DISPDRV", q=True, ni=True) == 0: return
		sElementName = mc.optionMenu("om_elements2_DISPDRV", q=True, v=True)
		sIconElements = mc.textField("le_iconElements_DISPDRV", q=True, tx=True)
		listIconElements = sIconElements.split(" ")
		if sElementName in listIconElements: return
		listIconElements.append(sElementName)
		sIconElements = ""
		for sEN in listIconElements:
			sEN = sEN.strip()
			if sEN == "": continue
			sIconElements += sEN+" "
		sIconElements.strip()
		mc.textField("le_iconElements_DISPDRV", e=True, tx=sIconElements)

	def __createIcon(self, *arg):

		# create new icon
		listElementNames = []
		for sElementName in mc.textField("le_iconElements_DISPDRV", q=True, tx=True).split(" "):
			sElementName = sElementName.strip()
			if sElementName == "": continue
			listElementNames.append(sElementName)
		self.__core.addIcon(listElementNames)
		self.__updateIconsList()

		# focus on it and update ui accordingly
		sNewId = str(self.__core.numIcons() - 1)
		listMenuItems = mc.optionMenu("om_icons_DISPDRV", q=True, ill=True)
		for sMenuItem in listMenuItems:
			sLabel = mc.menuItem(sMenuItem, q=True, l=True)
			sId = sLabel.split("]")[0].replace("[", "")
			if sId == sNewId:
				mc.optionMenu("om_icons_DISPDRV", e=True, v=sLabel)

		self.__isDataDirty = True
		self.__updateIconItems()

		if mc.checkBox("cb_autoSave_DISPDRV", q=True, v=True) == True:
			self.__saveFile(True)

	def __updateIcon(self, *arg):

		if mc.optionMenu("om_icons_DISPDRV", q=True, ni=True) == 0: return
		nId = int(mc.optionMenu("om_icons_DISPDRV", q=True, v=True).split(" ")[0].replace("[", "").replace("]", ""))
		listElementNames = []
		for sElementName in mc.textField("le_iconElements_DISPDRV", q=True, tx=True).split(" "):
			sElementName = sElementName.strip()
			if sElementName == "": continue
			listElementNames.append(sElementName)
		self.__core.setIcon(nId, listElementNames)

		self.__isDataDirty = True
		self.__updateIconsList()

		if mc.checkBox("cb_autoSave_DISPDRV", q=True, v=True) == True:
			self.__saveFile(True)

	def __deleteIcon(self, *arg):

		if mc.optionMenu("om_icons_DISPDRV", q=True, ni=True) == 0: return
		nId = int(mc.optionMenu("om_icons_DISPDRV", q=True, v=True).split(" ")[0].replace("[", "").replace("]", ""))
		self.__core.removeIcon(nId)

		self.__isDataDirty = True
		self.__updateIconsList()

		if mc.checkBox("cb_autoSave_DISPDRV", q=True, v=True) == True:
			self.__saveFile(True)

	def __convertIconToCurves(self, *arg):

		if mc.optionMenu("om_icons_DISPDRV", q=True, ni=True) == 0: return
		nId = int(mc.optionMenu("om_icons_DISPDRV", q=True, v=True).split(" ")[0].replace("[", "").replace("]", ""))
		listElementNames = self.__core.getIcon(nId)
		for sElementName in listElementNames:
			sCurve = self.__core.getElement(sElementName).convertToCurve()
			mc.rename(sCurve, sElementName+"#")

	def __previewIcon(self, *arg):

		if mc.checkBox("cb_previewIcon_DISPDRV", q=True, v=True) == True:

			if mc.optionMenu("om_elements2_DISPDRV", q=True, ni=True) == 0: return
			# load the plug-in
			if mc.pluginInfo("SOuP", q=True, l=True) == False:
				try: mc.loadPlugin(os.path.split(__file__)[0]+"/SOuP.so", qt=True)
				except: mc.loadPlugin("SOuP", qt=True)
			# create preview node
			if mc.objExists("iconsDesignerPreviewShape") == False:
				mc.createNode("displayDriver", n="iconsDesignerPreviewShape", ss=True)
				mc.connectAttr("iconsDesignerPreviewShape.inIconData[0]", "iconsDesignerPreviewShape.inIconData[1]")
				mc.disconnectAttr("iconsDesignerPreviewShape.inIconData[0]", "iconsDesignerPreviewShape.inIconData[1]")
				mc.connectAttr("iconsDesignerPreview.worldMatrix", "iconsDesignerPreviewShape.inIconData[0].iconWorldMatrix")
			# set config file
			if self.__tempFilePath == None:
				oFile = tempfile.NamedTemporaryFile(prefix="iconsDesignerPreview_", delete=False)
				oFile.close()
				self.__tempFilePath = oFile.name
			self.__core.save(self.__tempFilePath, bQuiet=True)
			mc.setAttr("iconsDesignerPreview.iconsConfigFile", self.__tempFilePath, typ="string")
			mc.setAttr("iconsDesignerPreview.reloadIconsData", True)
			# set icon id
			nId = nId = int(mc.optionMenu("om_icons_DISPDRV", q=True, v=True).split(" ")[0].replace("[", "").replace("]", ""))
			mc.setAttr("iconsDesignerPreview.inIconData[0].iconStyle", nId)
			mc.setAttr("iconsDesignerPreview.inIconData[0].iconStyleSelected", nId)
		else:
			# delete preview node
			if mc.objExists("iconsDesignerPreviewShape") == True:
				sXform = mc.listRelatives("iconsDesignerPreviewShape", pa=True, p=True)[0]
				try: mc.delete(sXform)
				except:
					mm.warning('Cannot delete node "iconsDesignerPreview".')
