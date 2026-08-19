def sampleSelectedTags():
	
	tagName = [
	        "B1_131_RA_H_01"
	      ]
	tagPath = [
	        "[JSOQUVBMBSRV01]RM HUM/B1_131_RA_H_01/Present_Value"
	      ]
	deviceType = [
	        "Hum"
	      ]
	inst = [
	        "Hum"
	      ]
	headers = ["tagName","tagPath","deviceType","inst"]
	data = [[a,b,c,d] for a,b,c,d in zip(tagName, tagPath, deviceType, inst)]
	return system.dataset.toDataSet(headers, data)


def aggregateTagsByType(selectedTags):
	"""
		selectedTags: dataset containing tagname, tagpath, deviceType, inst
	"""
	selectedTags = system.dataset.toPyDataSet(selectedTags)
	tags_by_inst = {
		    "Temp": [],
		    "Hum": [],
		    "DP": []
    }

	for row in selectedTags:
	    inst_type = str(row["inst"])
	    if inst_type in tags_by_inst:  
	        tags_by_inst[inst_type].append(row["tagPath"])
	
	return tags_by_inst

def getTagDataForTrending_QF(tagPaths, startDate, endDate, offset, interval):
	data = system.tag.queryTagHistory(paths=tagPaths,startDate=startDate,endDate=endDate,returnSize=-1,ignoreBadQuality=False,noInterpolation=True,returnQuality=True,returnFormat = 'Tall',timeout=900000)
	colCount = data.getColumnCount()
	data = system.dataset.toPyDataSet(data)
	adjusted_times = []
	for row in data:
		adjusted_time = system.date.addHours(row[-1], offset)
		adjusted_times.append(adjusted_time)
	
	return system.dataset.addColumn(data, colCount, adjusted_times, "t_stamp_offset", type(startDate))

def getTagSummaryData(tagPaths, startDate, endDate):
	calculations = ["Minimum","Maximum","SimpleAverage"]
	data = system.tag.queryTagCalculations(tagPaths, calculations, startDate, endDate)
	data = system.dataset.toPyDataSet(data)
	alms = ["HI","HIHI","LO","LOLO"]
	
	#10 distinct color to be used in the report template summary pages
	colors = [	"#E6194B", "#3CB44B", "#FFE119", "#4363D8", "#F58231", "#911EB4", "#42D4F4", "#F032E6", "#BFEF45", "#FABED4"]
	result = []
	for i, row in enumerate(data):
		tagname = tagPaths[i].split('/')[1]
		minVal, maxVal, avgVal = row["Minimum"], row["Maximum"], row["SimpleAverage"]
		alarmTagPath = str(tagPaths[i]).replace('Present_Value','')+"Alarm Limits/{}_ALM_LIMIT"
		alm_limits = [system.tag.readBlocking([alarmTagPath.format(alm)])[0].value for alm in alms]
		result.append([colors[i], tagname, minVal, maxVal, avgVal]+alm_limits)
	
	return system.dataset.toDataSet(["color", "tagName","min","max", "avg"]+alms, result)

def generateReportData_QF(selectedTags, startDate, endDate, offset, interval):
	data_by_inst = {}
	inst_types = ["Temp", "Hum", "DP"]

	for inst_type, tagPaths in aggregateTagsByType(selectedTags).items():
		if tagPaths:
			data_by_inst[inst_type] = [
	            getTagSummaryData(tagPaths, startDate, endDate),
	            getTagDataForTrending_QF(tagPaths, startDate, endDate, offset, interval)
	        ]
		elif inst_type in inst_types:  # Check if it's a default type
			data_by_inst[inst_type] = None
	return data_by_inst