def Calc(TagProvider, MachineName, startDate, endDate):

    lotNumTag        = "[%s]PROD_Setup_LOT_Number/%s_PROD_Setup_LOT_Number/Present_Value"                             % (TagProvider, MachineName)
    totalPartsTag    = "[%s]PV_AutoScreen_TotalParts/%s_PV_AutoScreen_TotalParts/Present_Value"                       % (TagProvider, MachineName)
    totalGoodTag     = "[%s]PV_AutoScreen_GoodParts_CNT/%s_PV_AutoScreen_GoodParts_CNT/Present_Value"                 % (TagProvider, MachineName)
    totalRejectsTag  = "[%s]PV_AutoScreen_RejectParts_CNT/%s_PV_AutoScreen_RejectParts_CNT/Present_Value"             % (TagProvider, MachineName)
    totalPurgedTag   = "[%s]PV_AutoScreen_PurgedSyringeQTY/%s_PV_AutoScreen_PurgedSyringeQTY/Present_Value"           % (TagProvider, MachineName)
    syringeRejectTag = "[%s]PV_AutoScreen_Rejects_SyringeFill_CNT/%s_PV_AutoScreen_Rejects_SyringeFill_CNT/Present_Value" % (TagProvider, MachineName)
    visionRejectTag  = "[%s]PV_AutoScreen_Rejects_Vision_CNT/%s_PV_AutoScreen_Rejects_Vision_CNT/Present_Value"       % (TagProvider, MachineName)
    capRejectTag     = "[%s]PV_AutoScreen_Rejects_CapTorque_CNT/%s_PV_AutoScreen_Rejects_CapTorque_CNT/Present_Value" % (TagProvider, MachineName)

    return Test.KPI.BatchSFM.getData(
        lotNumTag, startDate, endDate,
        totalPartsTag, totalGoodTag, totalRejectsTag,
        totalPurgedTag, syringeRejectTag, visionRejectTag, capRejectTag
    )


def getProductionSummary(dataset, startDate, endDate, batchTag):
    if dataset is None or dataset.getRowCount() == 0:
        return {
            "totalGood"        : 0,
            "totalRejects"     : 0,
            "totalParts"       : 0,
            "totalTimeRunning" : 0,
            "totalDuration"    : 0
        }

    totalGood    = 0
    totalRejects = 0
    totalParts   = 0

    for row in range(dataset.getRowCount()):
        totalGood    += dataset.getValueAt(row, "Total Good")    or 0
        totalRejects += dataset.getValueAt(row, "Total Rejects") or 0
        totalParts   += dataset.getValueAt(row, "Total Parts")   or 0
	
    totalDuration    = Test.KPI.BatchSFM.getTotalDuration(dataset, "Duration")
    uptimeInfo       = system.tag.queryTagHistory(
        paths     = [batchTag],
        startDate = startDate,
        endDate   = endDate
    )
    totalTimeRunning = Test.KPI.BatchSFM.getTimeRunning(uptimeInfo)

    return {
        "totalGood"        : int(totalGood),
        "totalRejects"     : int(totalRejects),
        "totalParts"       : int(totalParts),
        "totalTimeRunning" : totalTimeRunning,
        "totalDuration"    : totalDuration
    }


def getProductionByPeriod(TagProvider, MachineName, period):
    now      = system.date.now()
    batchTag = "[%s]%s_PROD_BatchRunning" % (TagProvider, MachineName)

    year  = system.date.getYear(now)
    month = system.date.getMonth(now)

    if period.lower() == "year":
        startDate = system.date.parse(
            "%d-01-01 00:00:00" % year,
            "yyyy-MM-dd HH:mm:ss"
        )
    elif period.lower() == "month":
        startDate = system.date.parse(
            "%d-%02d-01 00:00:00" % (year, month + 1),
            "yyyy-MM-dd HH:mm:ss"
        )
    elif period.lower() == "week":
        dow            = system.date.getDayOfWeek(now)
        daysFromMonday = (dow - 2) % 7
        startDate      = system.date.midnight(system.date.addDays(now, -daysFromMonday))
    else:
        system.util.getLogger("SFM").error(
            "getProductionByPeriod: invalid period '%s'" % period
        )
        return "{}"

    dataset = Calc(TagProvider, MachineName, startDate, now)
   
    summary = getProductionSummary(dataset, startDate, now, batchTag)
    return system.util.jsonEncode(summary)


def getSFMGaugeData(TagProvider, MachineName, startDate, endDate):

    emptyReturn = {
        "uptime"        : 0,
        "downtime"      : 0,
        "totalGoodParts": 0,
        "totalParts"    : 0,
        "totalRejects"  : 0,
        "batchdata"     : system.dataset.toDataSet([], []),
        "isActive"      : 0
    }

    try:
        Autorun          = "[%s]%s_PROD_AutoRun"      % (TagProvider, MachineName)
        batchTag         = "[%s]%s_PROD_BatchRunning" % (TagProvider, MachineName)
        lotNumTag        = "[%s]PROD_Setup_LOT_Number/%s_PROD_Setup_LOT_Number/Present_Value"                             % (TagProvider, MachineName)
        totalPartsTag    = "[%s]PV_AutoScreen_TotalParts/%s_PV_AutoScreen_TotalParts/Present_Value"                       % (TagProvider, MachineName)
        totalGoodTag     = "[%s]PV_AutoScreen_GoodParts_CNT/%s_PV_AutoScreen_GoodParts_CNT/Present_Value"                 % (TagProvider, MachineName)
        totalRejectsTag  = "[%s]PV_AutoScreen_RejectParts_CNT/%s_PV_AutoScreen_RejectParts_CNT/Present_Value"             % (TagProvider, MachineName)
        totalPurgedTag   = "[%s]PV_AutoScreen_PurgedSyringeQTY/%s_PV_AutoScreen_PurgedSyringeQTY/Present_Value"           % (TagProvider, MachineName)
        syringeRejectTag = "[%s]PV_AutoScreen_Rejects_SyringeFill_CNT/%s_PV_AutoScreen_Rejects_SyringeFill_CNT/Present_Value" % (TagProvider, MachineName)
        visionRejectTag  = "[%s]PV_AutoScreen_Rejects_Vision_CNT/%s_PV_AutoScreen_Rejects_Vision_CNT/Present_Value"       % (TagProvider, MachineName)
        capRejectTag     = "[%s]PV_AutoScreen_Rejects_CapTorque_CNT/%s_PV_AutoScreen_Rejects_CapTorque_CNT/Present_Value" % (TagProvider, MachineName)

        batchData = Test.KPI.BatchSFM.getData(
            lotNumTag, startDate, endDate,
            totalPartsTag, totalGoodTag, totalRejectsTag, totalPurgedTag,
            syringeRejectTag, visionRejectTag, capRejectTag
        )

        if batchData is None:
            batchData = system.dataset.toDataSet([], [])

        # ── Sum from dataset — includes both valid lots and NO_LOT rows ────────
        totalGoodParts  = Test.KPI.BatchSFM.getTotalColumn(batchData, "Total Good")
        totalPartsCount = Test.KPI.BatchSFM.getTotalColumn(batchData, "Total Parts")
        totalRejects    = Test.KPI.BatchSFM.getTotalColumn(batchData, "Total Rejects")

        totalDuration    = Test.KPI.BatchSFM.getTotalDuration(batchData, "Duration")
        uptimeInfo = system.tag.queryTagHistory(
    paths     = [Autorun],
    startDate = startDate,
    endDate   = endDate
)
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

        # ── Live active status ────────────────────────────────────────────────
        try:
            liveRead    = system.tag.readBlocking([batchTag])[0]
            autorunRead = system.tag.readBlocking([Autorun])[0]
            isActive    = 1 if (
                liveRead.value
                and str(liveRead.quality) == "Good"
                and autorunRead.value
            ) else 0
        except Exception as e:
            system.util.getLogger("SFM").error("isActive error: " + str(e))
            isActive = 0

        return {
            "uptime"        : uptime,
            "downtime"      : downtime,
            "totalGoodParts": totalGoodParts,
            "totalParts"    : totalPartsCount,
            "totalRejects"  : totalRejects,
            "batchdata"     : batchData,
            "isActive"      : isActive
        }

    except Exception as e:
        system.util.getLogger("SFM").error("getSFMGaugeData error: " + str(e))
        return emptyReturn