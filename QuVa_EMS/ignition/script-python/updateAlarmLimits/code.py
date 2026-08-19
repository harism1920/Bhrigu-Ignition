'''results = system.tag.browse("[EMSGRV02]/RM PI Diffs")
tagNames = system.db.runQuery("SELECT deviceName, alarmLOLO, alarmLO FROM Devices")

#for i in range(len(tagNames)):
#	print(tagNames[i]["deviceName"])

for i in results.getResults():
	stringPath = str(i['fullPath'])

	for y in range(len(tagNames)):
		if tagNames[y]['deviceName'] in stringPath:
			valueLOLO = tagName[y]['alarmLOLO']
			valueLO = tagName[y]['alarmLO']
			system.tag.writeAsync(stringPath + "/Alarms Limits/LOLO_ALM_LIM", valueLOLO)
			system.tag.writeAsync(stringPath + "/Alarms Limits/LO_ALM_LIM", valueLO)
'''