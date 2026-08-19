def UTCcorrection(dateval,TimeZoneID):
	from java.util import TimeZone
	from java.time import ZoneId, Instant, ZonedDateTime
	from java.sql import Timestamp
	from datetime import time, datetime, timedelta
	
	if TimeZoneID == "UTC":
		currenttime = dateval
	else:
		#testtime = datetime.now().isoformat()
		#testtime = dateval.isoformat()  #Didnt work since sql.Timestamp does not have .isoformat() property
		
		testtime = dateval.toInstant().toString()
		
		instant1 = Instant.parse(str(testtime))
		#desiredZone = ZoneId.of("America/Los_Angeles")
		#pstDateTime = instant1.atZone(desiredZone)
		offset = ZoneId.of( TimeZoneID ).getRules().getOffset( instant1 )
		test = instant1.atOffset( offset )
		
		currenttime = Timestamp(dateval.getTime() + (1000 * 60 * 60 * int(str(offset)[0:3])))
		
		dateval = datetime(dateval.year + 1900, dateval.month + 1, dateval.date, dateval.getHours(), dateval.getMinutes(), dateval.getSeconds())
		currenttime = dateval + timedelta(hours=int(str(offset)[0:3]))
		#print currenttime
		#print int(str(offset)[0:3])
	return currenttime
	
def UTCcorrection2(dateval,TimeZoneID):
	from java.util import TimeZone
	from java.time import ZoneId, Instant, ZonedDateTime
	from java.sql import Timestamp
	from datetime import time, datetime, timedelta
	
	if TimeZoneID == "UTC":
			currenttime = dateval
	else:
		#testtime = datetime.now().isoformat()
		testtime = dateval.isoformat()  #Didnt work since sql.Timestamp does not have .isoformat() property
		
		#testtime = dateval.toInstant().toString()
		
		instant1 = Instant.parse(str(testtime)+"Z")
		#desiredZone = ZoneId.of("America/Los_Angeles")
		#pstDateTime = instant1.atZone(desiredZone)
		#offset = ZoneId.of( "America/Los_Angeles" ).getRules().getOffset( instant1 )
		offset = ZoneId.of( TimeZoneID ).getRules().getOffset( instant1 )
		test = instant1.atOffset( offset )
		
		#currenttime = Timestamp(dateval.getTime() + (1000 * 60 * 60 * int(str(offset)[0:3])))
		#dateval = datetime(dateval.year + 1900, dateval.month + 1, dateval.date, dateval.getHours(), dateval.getMinutes(), dateval.getSeconds())
		currenttime = dateval + timedelta(hours=int(str(offset)[0:3]))
		#print currenttime
		#print int(str(offset)[0:3])
	return currenttime
	
	
	
def tagsListFunc(tagsDS):
	#Used to convert TagsSelected dataset to comma-separated list.
	
	#tagsDS = data['TagsSelected']
	#tagsList = []
	
	for row in range(tagsDS.getRowCount()):
		#if "[EMSGRV01]" or "[EMSGRV02]" in tagsDS.getValueAt(row, 0):
		if "[Ignition_ubuntu_edge]" in tagsDS.getValueAt(row, 0):
			tagPath = tagsDS.getValueAt(row, 0).split(']')[1]
			if row == 0:
				tagsList = tagPath +','
			elif row == tagsDS.getRowCount()-1:
				tagsList = tagsList + tagPath 
				#tagsList.append(tagsDS.getValueAt(row, 0))
			else:
				tagsList = tagsList + tagPath +','
				#tagsList.append(tagsDS.getValueAt(row, 0)+',')
		else:
			if row == 0:
				tagsList = tagsDS.getValueAt(row, 0)+','
			elif row == tagsDS.getRowCount()-1:
				tagsList = tagsList + tagsDS.getValueAt(row, 0)
				#tagsList.append(tagsDS.getValueAt(row, 0))
			else:
				tagsList = tagsList + tagsDS.getValueAt(row, 0)+','
	return tagsList

def reportSchedule(deviceTypes):
	
	tagsList = []
	#providers = ["[EMSGRV01]","[EMSGRV02]"]
	providers = ["[Ignition_ubuntu_edge]"]
		
	for provider in providers:
		folders = system.tag.browse(provider)
		
		for i in folders:
			if str(i['name']) == deviceTypes:
				if "_types" not in str(i['fullPath']) and "Server" not in str(i['fullPath']):
					tags = system.tag.browse(str(i['fullPath']))
					for tag in tags:
						tagsList.append([str(tag['fullPath'])])
	
	tagsDS = system.dataset.toDataSet(["TagsSelected"],tagsList)
	return tagsDS

def dateFormatName(date):
	from datetime import datetime
	return date.strftime("%d%b%Y %H-%M-%S %Z")
					
'''def rangeClass(rangeLO, EU, sqlquery, colCount, colors, position_DEGC_n25_to_n15, 
				position_IWC_003_to_006, position_DEGC_n190_to_n170, position_DEGC_n90_to_n70,
				position):	
	
	for f in rangeLO:
		for g in f:
			rangeLO = g
			
			#DEGC_n25_to_n15
			if rangeLO > -30 and rangeLO < -20 and EU == "DEGC":
				sqlquery = system.dataset.addColumn(sqlquery,colCount+3, [colors.getValueAt(position_DEGC_n25_to_n15,0)], "color",str)
				position_DEGC_n25_to_n15 += 1
				DEGC_n25_to_n15 = 1 #True
				
			#IWC_003_to_006
			elif rangeLO == 0.03 and EU == "IWC":
				sqlquery = system.dataset.addColumn(sqlquery,colCount+3, [colors.getValueAt(position_IWC_003_to_006,0)], "color",str)
				position_IWC_003_to_006 += 1
				IWC_003_to_006 = 1 #True
			
			#DEGC_n190_to_n170
			elif rangeLO == -190 and EU == "DEGC":
				sqlquery = system.dataset.addColumn(sqlquery,colCount+3, [colors.getValueAt(position_DEGC_n190_to_n170,0)], "color",str)
				position_DEGC_n190_to_n170 += 1
				DEGC_n190_to_n170 = 1 #True
			
			#DEGC_n90_to_n70	
			elif rangeLO == -90 and EU == "DEGC":
				sqlquery = system.dataset.addColumn(sqlquery,colCount+3, [colors.getValueAt(position_DEGC_n90_to_n70,0)], "color",str)
				position_DEGC_n90_to_n70 += 1
				DEGC_n90_to_n70 = 1 #True
				return sqlquery, position
			else:
				sqlquery = system.dataset.addColumn(sqlquery,colCount+3, [colors.getValueAt(position,0)], "color",str)
				position += 1
				
			return sqlquery, position, position_DEGC_n25_to_n15, position_IWC_003_to_006, position_DEGC_n190_to_n170, position_DEGC_n90_to_n70, DEGC_n25_to_n15, IWC_003_to_006, DEGC_n190_to_n170, DEGC_n90_to_n70 