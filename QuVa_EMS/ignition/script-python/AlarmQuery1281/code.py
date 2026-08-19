def sampleSelectedTags():
	
	tagName = [
	        "B2_1413_1407_DP_01", "B2_1412_1413_DP_01", "B2_1405_1406_DP_01"
	      ]
	tagPath = [
	        "[JSOQUVBMBSRV01]DP/B2_1413_1407_DP_01/Present_Value", "[JSOQUVBMBSRV01]DP/B2_1412_1413_DP_01/Present_Value", "[JSOQUVBMBSRV01]DP/B2_1405_1406_DP_01/Present_Value"
	      ]
	deviceType = [
	        "DP", "DP", "DP"
	      ]
	inst = [
	        "DP", "DP", "DP"
	      ]
	headers = ["tagName","tagPath","deviceType","inst"]
	data = [[a,b,c,d] for a,b,c,d in zip(tagName, tagPath, deviceType, inst)]
	return system.dataset.toDataSet(headers, data)