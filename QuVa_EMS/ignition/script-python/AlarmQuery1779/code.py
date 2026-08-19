def sampleSelectedTags():
	
	tagName = [
	        "BL_BLDG1_CR_4_MAL_4_DP"
	      ]
	tagPath = [
	        "[JSOQUVBMBSRV01]DP/BL_BLDG1_CR_4_MAL_4_DP/Present_Value"
	      ]
	deviceType = [
	        "DP"
	      ]
	inst = [
	        "DP"
	      ]
	headers = ["tagName","tagPath","deviceType","inst"]
	data = [[a,b,c,d] for a,b,c,d in zip(tagName, tagPath, deviceType, inst)]
	return system.dataset.toDataSet(headers, data)