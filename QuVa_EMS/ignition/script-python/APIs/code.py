def getBattery(sensor,result):
	client = system.net.httpClient(bypassCertValidation=False)
	output = client.get('http://10.105.200.40:5000/json/SensorGetExtended', headers = {'APIKeyID': 'sMj4b8IAbYhf', 'APISecretKey': 'no5Z5SY96F2zzSIFCbbgyVoc80HXLEMU'}, params = {"sensorID":int(sensor)})
	return float(output.json['Result'][result])
	
def getData(startTime, endTime, sensorID, tp):
	start = system.date.format(system.date.fromMillis(startTime),"yyyy-MM-dd HH:mm:ss")
	end = system.date.format(system.date.fromMillis(endTime),"yyyy-MM-dd HH:mm:ss")
	
	client = system.net.httpClient(bypassCertValidation=False)
	output = client.get('http://10.105.200.40:5000/json/SensorDataMessages', headers = {'APIKeyID': '8lFIUozJVboe', 'APISecretKey': 'OFc0LxSJm7qekUxlkqJFPTV1ppknvcLl'}, params = {"sensorID":sensorID, "fromDate": start, "toDate":end})
	import re
	results = output.json['Result']
	datalist = []
	#logger = system.util.getLogger("myLogger")
	#logger.info(str(results))
	
	for result in results:
		diction = {}
		if 'REF' in tp:
			diction['value'] = float(result['Data'])
		elif 'HUM' in tp:
			diction['value'] = float(result['Data'].split(',')[0])
		else:
			diction['value'] = float(result['Data'].split(',')[1])			
		#logger.info(str(result['Data']))
		s=str(result['MessageDate'])
		match = re.search(r'\d+',s)
		if match:
			timestamp = long(match.group())
			diction['tstamp'] = timestamp
			#logger.info(str(timestamp))
		datalist.append(diction)
#logger.info(str(datalist))
	return datalist
	
		
	
def getSignal(sensor):
	client = system.net.httpClient(bypassCertValidation=False)
	output = client.get('http://10.105.200.40:5000/json/SensorGetExtended', headers = {'APIKeyID': 'sMj4b8IAbYhf', 'APISecretKey': 'no5Z5SY96F2zzSIFCbbgyVoc80HXLEMU'}, params = {"sensorID":int(sensor)})
	return float(output.json['Result']['SignalStrength'])