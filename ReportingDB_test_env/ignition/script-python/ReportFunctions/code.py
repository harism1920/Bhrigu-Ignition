'''
	Function: UTCCorrection()
	Inputs: 
		dateval - timestamp in java.util.Date format
		TimeZoneID - alpha code for timezone (i.e. "UTC", "America/Los_Angeles")
	Purpose: (1) Convert java.util.Date to python datetime. (2) Convert timestamp to client timezone from UTC (necessary when host = UTC and client doesn't).
'''
def UTCcorrection(dateval,TimeZoneID):

	#1A: Importing java libraries.
	#1B: If incoming dateval has a timezone of "UTC", java.util.Date is converted to python datetime with no offset correction.
	#1C: If incoming dateval does not have a timezone of "UTC", , java.util.Date is converted to python datetime with an offset correction.
			# Note in this scenario, the tim must be converted to an instant before a python datetime so that the java functions can be used to determine the offset.
	
	#1A
	from java.util import TimeZone
	from java.time import ZoneId, Instant, ZonedDateTime
	from java.sql import Timestamp
	from datetime import time, datetime, timedelta
	
	#1B
	if TimeZoneID == "UTC":
		dateval = datetime(dateval.year + 1900, dateval.month + 1, dateval.date, dateval.getHours(), dateval.getMinutes(), dateval.getSeconds())
		currenttime = dateval
	#1C
	else:
	
		instant = dateval.toInstant().toString()
		dateval = datetime(dateval.year + 1900, dateval.month + 1, dateval.date, dateval.getHours(), dateval.getMinutes(), dateval.getSeconds())
		
		instant = Instant.parse(str(instant))
		offset = ZoneId.of( TimeZoneID ).getRules().getOffset( instant )
		
		currenttime = dateval + timedelta(hours=int(str(offset)[0:3]))

		return currenttime
	
def UTCcorrection2(dateval, TimeZoneID):
    from java.time import ZoneId, Instant
    from datetime import datetime, timedelta

    try:
        if TimeZoneID == "UTC" or TimeZoneID == "Etc/UTC":
            return dateval

        testtime = dateval.isoformat()
        instant1 = Instant.parse(str(testtime) + "Z")
        offset   = ZoneId.of(TimeZoneID).getRules().getOffset(instant1)
        
        # FIX: handle "Z" offset and non-numeric offsets safely
        offsetStr = str(offset)
        if offsetStr == "Z" or offsetStr == "+00:00":
            offsetHrs = 0
        else:
            offsetHrs = int(offsetStr[0:3])
        
        return dateval + timedelta(hours=offsetHrs)

    except Exception as e:
        print("UTCcorrection2 error:", str(e))
        return dateval
        
def UTCcorrection3(dateval, TimeZoneID):

    from java.time import ZoneId, Instant
    from java.util import Date

    try:

        if dateval is None:
            return None

        if TimeZoneID in ["UTC", "Etc/UTC"]:
            return dateval

        # ----------------------------------
        # Convert java.util.Date -> Instant
        # ----------------------------------
        instant = Instant.ofEpochMilli(dateval.getTime())

        zone = ZoneId.of(TimeZoneID)

        offset = zone.getRules().getOffset(instant)

        offsetMillis = offset.getTotalSeconds() * 1000

        # ----------------------------------
        # Apply offset
        # ----------------------------------
        correctedMillis = dateval.getTime() + offsetMillis

        return Date(correctedMillis)

    except Exception as e:
        print "UTCcorrection3 error:", str(e)
        return dateval
	
##########################

	
def tagsListFunc(tagsDS):
	#Used to convert TagsSelected dataset to comma-separated list.
	
	#tagsDS = data['TagsSelected']
	#tagsList = []
	
	for row in range(tagsDS.getRowCount()):
		#if "[EMSGRV01]" or "[EMSGRV02]" in tagsDS.getValueAt(row, 0):
		#if "[Ignition_ubuntu_edge]" in tagsDS.getValueAt(row, 0):
		# 12/29/2023: Updated if statement to include the addition of the 3 Syringe Filler providers in order for Syringe Filler tags to show up on Alarms Report when selected.
		if "[USBMBEDGE01]" or "[USBMBEDGE02]" or "[USBMBEDGE03]" or "[Ignition_ubuntu_edge]" in tagsDS.getValueAt(row, 0):	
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
	providers = ["[JSOQUVBMBSRV01]"]
		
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

def convert_timestamp(ms_timestamp):
	from datetime import datetime
	from datetime import timedelta
    #"""Convert milliseconds since epoch to human-readable timestamp."""
	return datetime.utcfromtimestamp(ms_timestamp / 1000).strftime("%Y-%m-%d %H:%M:%S")

def convert_duration(ms_duration):
	from datetime import datetime
	from datetime import timedelta
	
    #Convert milliseconds to a duration string (days, hours, minutes, seconds)."""
	duration = timedelta(milliseconds=ms_duration)
	days = duration.days
	hours, remainder = divmod(duration.seconds, 3600)
	minutes, seconds = divmod(remainder, 60)
	return str(days)+" days, "+str(hours)+":"+str(minutes)+":"+str(seconds)


def dateFormatName(date):
	from datetime import timedelta
	from datetime import datetime
	return date.strftime("%d%b%Y %H-%M-%S %Z")
	
	
def UTCcorrectionForReport(dateval, TimeZoneID):
    """
    Wrapper that handles both java.util.Date and 
    python datetime inputs safely
    """
    from java.time import ZoneId, Instant
    from datetime import datetime, timedelta
    
    try:
        # Handle java.util.Date
        if hasattr(dateval, 'toInstant'):
            instant    = dateval.toInstant().toString()
            dt         = datetime(
                dateval.year + 1900,
                dateval.month + 1,
                dateval.date,
                dateval.getHours(),
                dateval.getMinutes(),
                dateval.getSeconds()
            )
            instant    = Instant.parse(str(instant))
            offset     = ZoneId.of(TimeZoneID).getRules().getOffset(instant)
            offsetHrs  = int(str(offset)[0:3])
            return dt + timedelta(hours=offsetHrs)
        
        # Handle python datetime
        elif hasattr(dateval, 'isoformat'):
            instant    = Instant.parse(dateval.isoformat() + "Z")
            offset     = ZoneId.of(TimeZoneID).getRules().getOffset(instant)
            offsetHrs  = int(str(offset)[0:3])
            return dateval + timedelta(hours=offsetHrs)
        
        else:
            return dateval
            
    except Exception as e:
        print("UTCcorrectionForReport error:", str(e))
        return dateval	
	
def toEST(dateObj):
    if dateObj is None:
        return None

    from java.time import ZoneId
    from java.time import Instant
    from java.time import ZonedDateTime
    from java.util import Date

    instant = dateObj.toInstant()

    est = ZonedDateTime.ofInstant(
        instant,
        ZoneId.of("America/New_York")
    )

    return Date.from(est.toInstant())
	
################################################### Alarm and Audit new functions for ReportingDB

def getAlarmSummary(sourcesCsv, startDate, endDate, db_provider="ReportingDB"):
    query = "EXEC dbo.usp_Report_AlarmSummary ?, ?, ?"
    return system.db.runPrepQuery(query, [sourcesCsv, startDate, endDate], db_provider)


def getAlarmDetail(sourcesCsv, startDate, endDate, db_provider="ReportingDB"):
    query = "EXEC dbo.usp_Report_AlarmDetail ?, ?, ?"
    return system.db.runPrepQuery(query, [sourcesCsv, startDate, endDate], db_provider)


def getAuditSummary(startDate, endDate, db_provider="ReportingDB"):
    query = "EXEC dbo.usp_Report_AuditSummary ?, ?"
    return system.db.runPrepQuery(query, [startDate, endDate], db_provider)


def getAuditEvents(startDate, endDate, actor=None, actionLike=None, targetLike=None,
                   db_provider="ReportingDB"):
    query = "EXEC dbo.usp_Report_AuditEvents ?, ?, ?, ?, ?"
    return system.db.runPrepQuery(query, [startDate, endDate, actor, actionLike, targetLike], db_provider)


def getFreshness(db_provider="ReportingDB"):
    """Returns the freshness dataset directly. Two rows: 'alarms' and 'audit'."""
    query = "EXEC dbo.usp_Report_AlarmAuditFreshness"
    return system.db.runPrepQuery(query, [], db_provider)


def _writeFreshness(data, "ReportingDB"):
    """Splits the two freshness rows into individual data keys for easier
    binding on the .rpt header. Defensive against the proc returning an
    unexpected row order or a missing stream (e.g. rollup never ran)."""
    ds = getFreshness("ReportingDB")

    data["freshness_alarms_as_of"]      = None
    data["freshness_alarms_status"]     = "unknown"
    data["freshness_alarms_row_count"]  = None
    data["freshness_audit_as_of"]       = None
    data["freshness_audit_row_count"]   = None

    # Use column indices, not names -- Ignition JDBC silently returns NULL for
    # non-aliased SQL columns when fetched by name. Proc emits 5 columns:
    # 0=data_stream, 1=source_name, 2=data_as_of, 3=last_run_row_count, 4=status
    for i in range(ds.getRowCount()):
        stream    = ds.getValueAt(i, 0)
        as_of     = ds.getValueAt(i, 2)
        row_count = ds.getValueAt(i, 3)
        status    = ds.getValueAt(i, 4)

        if stream == "alarms":
            data["freshness_alarms_as_of"]     = as_of
            data["freshness_alarms_status"]    = status
            data["freshness_alarms_row_count"] = row_count
        elif stream == "audit":
            data["freshness_audit_as_of"]      = as_of
            data["freshness_audit_row_count"]  = row_count
					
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