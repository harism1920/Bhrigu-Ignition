def PDT_browse(tagName):
	roomName = tagName.split('_')[0]
	filterName = "*"+roomName+"*"+"PDT*"
	browse = system.tag.browse(path = "[Ignition_ubuntu_edge]RM PI Diffs/", filter = {'name':filterName})
	PDT_results = browse.getResults() #We can then call getResults() on the BrowseResults variable, and store that in a variable called results.
	
	PI_HI = []
	PI_LO = []
	PDT = []
	
	for PDT_result in PDT_results:
		#PDT.append(
		PDT_value = system.tag.readBlocking(str(PDT_result['fullPath'])+"/Value")
		
		roomName_HI = PDT_result['name'].split('_')[0]
		filterName = "*"+roomName_HI+"*"+"PI*"
		browse = system.tag.browse(path = "[Ignition_ubuntu_edge]RM PI/",filter = {'name':filterName})
		results_HI = browse.getResults()
		
		for result_HI in results_HI:
			HI_value = system.tag.readBlocking(str(result_HI['fullPath'])+"/Value")
			#PDT.append([HI_value[0].value,result_HI['name']])
			
		roomName_LO = PDT_result['name'].split('_')[1]
		filterName = "*"+roomName_LO+"*"+"PI*"
		browse = system.tag.browse(path = "[Ignition_ubuntu_edge]RM PI/", filter = {'name':filterName})
		results_LO = browse.getResults()
		
		for result_LO in results_LO:
			LO_value = system.tag.readBlocking(str(result_LO['fullPath'])+"/Value")
			#PDT.append([LO_value[0].value,result_LO['name']])
		
		PDT.append([PDT_value[0].value,PDT_result['name'],HI_value[0].value,result_HI['name'],LO_value[0].value,result_LO['name']])
	return PDT
	
def range_browse(tagName):
	query = "SELECT Devices.rangeLO,Devices.rangeHI FROM Devices WHERE Devices.deviceName = ?"
	ranges = system.db.runPrepQuery(query, [tagName])
	return ranges
	