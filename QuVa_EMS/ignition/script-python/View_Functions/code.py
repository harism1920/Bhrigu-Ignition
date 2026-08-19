def syncViewTags(view):
	tags = []
	alarms = []
	def recurseTags(component,tags):
		for child in component.children:
			try:
				tagNames = str(child.props.params['tagName'])
					
				if "Array" in tagNames:
					for tag in child.props.params['tagName']:
						tags.append(tag)
				else:
					tags.append(tagNames)
			except:
				pass
			
			recurseTags(child,tags)
		return tags
		
	def recurseAlarms(component,alarms):
		for child in component.children:
	
			try:
				if child.props.params['alarmMessaging'] == True:
					tagNames = str(child.props.params['tagName'])
					if "Array" in tagNames:
						for tag in child.props.params['tagName']:
							alarms.append(tag)
					else:
						alarms.append(tagNames)
			except:
				pass
			recurseAlarms(child,alarms)
		return alarms
		
	return (recurseTags(view.rootContainer, tags)), (recurseAlarms(view.rootContainer, alarms))

	
			
'''
	syncEMSBanner Function:
		Syncs the tags in the view along with the folders associated with each tag.
		Results are used to define summary banners for EMS tags on layout screens.
		
		Inputs:
			view - the view that is searched through to find the tags. The components must have 'tagName' and 'tagFolder'
					parameters to work
				
'''	

	#	1A: sets up recurseTags function to recursively search through the component selected.
		#	2A: Loops through all child components of the current component.
			#	3A: Attempts to find the value of the 'tagName' parameter of the child component. Passes if none.
				#	4A: Attempts to find the value of the 'tagFolder' parameter of the child component. Passes only 
						# the tagFolder definition if none.
				#	4B: Converts arrays to python lists, then assigns tagNames to tags.
				#	4C: Converts arrays to python lists, then assigns tagFolders to folders.
				#	4D: If there are folders identified, then they are added to the banner list to create
						# tag paths. Otherwise, only tag names are passed.
def syncEMSBanner(view):
	banner = []
	
	#1A
	def recurseTags(component,banner):
		#2A
		for child in component.children:
			#3A
			try:
				tags = []
				folders = []
				providers =[]
				tagNames = str(child.props.params['tagName'])
				tagProviders = str(child.props.params['tagProvider'])
				
				#4A
				try:
					tagFolders = str(child.props.params['tagFolder'])
					folders = child.props.params['tagFolder']
				except:
					tagFolders = []
				#4B	
				if "Array" in tagNames:
					tags = child.props.params['tagName']
					providers = child.props.params['tagProvider']

					for index in range(len(tags)):
						if tagFolders != []:
							banner.append({'tagProvider':providers[index],'tagName':tags[index],'tagFolder':folders[index]})
						else:
							banner.append({'tagProvider':providers[index],'tagName':tags[index]})	
				else:
					if tagFolders != []:
						banner.append({'tagProvider':providers[index],'tagName':tagNames,'tagFolder':tagFolders})
					else:
						banner.append({'tagProvider':tagProviders,'tagName':tagNames})	

			except:
				pass
			
		return banner
		
	return (recurseTags(view.rootContainer, banner))