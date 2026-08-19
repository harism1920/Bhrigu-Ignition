def sampleSelectedTags():
	
	tagName = [
	        "B2_1600_RM_T_01", "B2_1601_STC_T_01", "B2_1601_RM_T_01", "B2_1102_RM_T_01"
	      ]
	tagPath = [
	        "[JSOQUVBMBSRV01]RM TEMP/B2_1600_RM_T_01/Present_Value", "[JSOQUVBMBSRV01]RM TEMP/B2_1601_STC_T_01/Present_Value","[JSOQUVBMBSRV01]RM TEMP/B2_1601_RM_T_01/Present_Value", "[JSOQUVBMBSRV01]RM TEMP/B2_1102_RM_T_01/Present_Value"
	      ]
	deviceType = [
	        "RM TEMP", "RM TEMP", "RM TEMP", "RM TEMP"
	      ]
	inst = [
	        "RM TEMP", "RM TEMP", "RM TEMP", "RM TEMP"
	      ]
	headers = ["tagName","tagPath","deviceType","inst"]
	data = [[a,b,c,d] for a,b,c,d in zip(tagName, tagPath, deviceType, inst)]
	return system.dataset.toDataSet(headers, data)