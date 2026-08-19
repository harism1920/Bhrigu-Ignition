def Calc(TagProvider, MachineName, Startdate, Enddate):
    batchNumTag   = "[%s]FILL/%s/batch_no"         % (TagProvider, MachineName)
    totalDosedTag = "[%s]FILL/%s/total_dosed_bags" % (TagProvider, MachineName)
    ejectedBagTag = "[%s]FILL/%s/ejected_bags"     % (TagProvider, MachineName)
    purgedBagTag  = "[%s]FILL/%s/purged_bags"      % (TagProvider, MachineName)

    # FIX: removed batchTag arg — getDataPlumatDevices no longer accepts it
    return Test.KPI.BatchPlumat.getDataPlumatDevices(
        batchNumTag,
        Startdate,
        Enddate,
        totalDosedTag,
        ejectedBagTag,
        purgedBagTag
    )


def getProductionSummary(dataset, startDate, endDate, batchTag):
    if dataset is None or dataset.getRowCount() == 0:
        return {
            "totalParts"      : 0,
            "totalRejects"    : 0,
            "totalPurged"     : 0,
            "totalTimeRunning": 0,
            "totalDuration"   : 0
        }

    totalParts   = 0
    totalRejects = 0
    totalPurged  = 0

    for row in range(dataset.getRowCount()):
        totalParts   += dataset.getValueAt(row, "Total Parts")   or 0
        totalRejects += dataset.getValueAt(row, "Total Rejects") or 0
        totalPurged  += dataset.getValueAt(row, "Total Purged")  or 0

    totalDuration = Test.KPI.BatchPlumat.getTotalDuration(dataset, "Duration")

    uptimeInfo = system.tag.queryTagHistory(
        paths      = [batchTag],
        startDate  = startDate,
        endDate    = endDate
    )

    totalTimeRunning = Test.KPI.BatchPlumat.getTimeRunning(uptimeInfo)

    return {
        "totalParts"      : int(totalParts),
        "totalRejects"    : int(totalRejects),
        "totalPurged"     : int(totalPurged),
        "totalTimeRunning": totalTimeRunning,
        "totalDuration"   : totalDuration
    }

	
def getProductionByPeriod(TagProvider, MachineName, period):
    now      = system.date.now()
    batchTag = "[%s]FILL/%s/Automatic_lockbit" % (TagProvider, MachineName)

    if period == "year":
        startDate = system.date.parse(
            "%d-01-01 00:00:00" % system.date.getYear(now),
            "yyyy-MM-dd HH:mm:ss"
        )
    elif period == "month":
        startDate = system.date.parse(
            "%d-%02d-01 00:00:00" % (system.date.getYear(now), system.date.getMonth(now) + 1),
            "yyyy-MM-dd HH:mm:ss"
        )
    elif period == "week":
        dow            = system.date.getDayOfWeek(now)
        daysFromMonday = (dow - 2) % 7
        startDate      = system.date.midnight(system.date.addDays(now, -daysFromMonday))
    else:
        raise ValueError("Invalid period '%s'. Use 'year', 'month', or 'week'." % period)

    dataset = Calc(TagProvider, MachineName, startDate, now)
    summary = getProductionSummary(dataset, startDate, now, batchTag)
    return system.util.jsonEncode(summary)


def getPlumatGaugeData(TagProvider, MachineName, startDate, endDate):
    emptyReturn = {
        "uptime"    : 0,
        "downtime"  : 0,
        "totalParts": 0,
        "data"      : system.dataset.toDataSet([], []),
        "isActive"  : 0
    }
    try:
        # FIX: removed hardcoded batchActive — all paths now derived from TagProvider/MachineName
		data = {
		    "batchActive"    : "[%s]FILL/%s/Automatic_lockbit"     % (TagProvider, MachineName),
		    "batchNumber"    : "[%s]FILL/%s/batch_no"         % (TagProvider, MachineName),
		    "ejectedBags"    : "[%s]FILL/%s/ejected_bags"     % (TagProvider, MachineName),
		    "purgedBags"     : "[%s]FILL/%s/purged_bags"      % (TagProvider, MachineName),
		    "totalDosedBags" : "[%s]FILL/%s/total_dosed_bags" % (TagProvider, MachineName),
		}
		
		batchActive     = data["batchActive"]
		batchNumber     = data["batchNumber"]
		totalPartsTag   = data["totalDosedBags"]
		totalRejectsTag = data["ejectedBags"]
		totalPurgedTag  = data["purgedBags"]
		
		batchData = Test.KPI.BatchPlumat.getDataPlumatDevices(
		    batchNumber,
		    startDate,
		    endDate,
		    totalPartsTag,
		    totalRejectsTag,
		    totalPurgedTag
		)
		
		if batchData is None:
		    batchData = system.dataset.toDataSet([], [])
		
		totalDuration = Test.KPI.BatchPlumat.getTotalDuration(batchData, "Duration")
		uptimeInfo = system.tag.queryTagHistory(
    paths     = [batchActive],
    startDate = startDate,
    endDate   = endDate
)
 
		totalGoodParts   = Test.KPI.BatchPlumat.getTotalColumn(batchData, "Total Parts")
		totalTimeRunning = Test.KPI.BatchSFM.getTimeRunning(uptimeInfo)
		
		print("totalDuration   :", totalDuration)
		print("totalTimeRunning:", totalTimeRunning)
		
		if totalDuration > 0:
			uptime   = round((totalTimeRunning / float(totalDuration)) * 100, 2)
			downtime = round(100.0 - uptime, 2)
			if downtime < 0:
			    downtime = 0.00
			    uptime   = 100.00
		else:
		    uptime   = 0.0
		    downtime = 0.0
		    

		try:
		    liveRead = system.tag.readBlocking([batchActive])[0]
		    isActive = 1 if (
		        liveRead.value and
		        str(liveRead.quality) == "Good"
		    ) else 0
		except Exception as e:
		    print("isActive error:", str(e))
		    isActive = 0
		
		return {
		    "uptime"    : uptime,
		    "downtime"  : downtime,
		    "totalParts": totalGoodParts,
		    "data"      : batchData,
		    "isActive"  : isActive
		    }

    except Exception as e:
        print("getPlumatGaugeData Error:", str(e))
        return emptyReturn