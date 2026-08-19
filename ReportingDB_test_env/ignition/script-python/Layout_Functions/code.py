def recurse_sensors(component, compareName, selectedComponents = None):
	#returns a list of components with compareName in their component name
	if selectedComponents is None:
		selectedComponents = []
	
	componentChildren = component.getChildren()
	if len(componentChildren) == 0:
		if compareName in component.meta.name:
			selectedComponents.append(component)
	else:
		for child in componentChildren:
			recurse_sensors(child, compareName, selectedComponents)
	return selectedComponents
	
	def resizeSensors(components, smallSizeWidth, largeSizeWidth, payload):
		for component in components:
			if "Sensor" in component.meta.name and payload['toggle'] == 1 and component.props.params.enabledPV == True:
				component.position.width = largeSizeWidth
				system.perspective.sendMessage('toggle-pv-response', payload={'toggle': True}, scope = "page")
			elif "Sensor" in component.meta.name and payload['toggle'] == 0:
				component.position.width = smallSizeWidth
				system.perspective.sendMessage('toggle-pv-response', payload={'toggle': False}, scope = "page")