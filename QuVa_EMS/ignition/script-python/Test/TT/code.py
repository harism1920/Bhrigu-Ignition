def getAvailableTags(filters=[], deviceType_only=False, inst_filter=None):
    query = {
        "options": {
            "includeUdtMembers": True,
            "includeUdtDefinitions": False
        },
        "condition": {
            "tagType": "AtomicTag",
            "attributes": {
                "values": [
                    "history"
                ],
                "requireAll": True
            },
            "quality": "good"
        },
        "returnProperties": [
            "tagType",
            "quality"
        ]
    }

    site_providers = {
        "BMB": ["JSOQUVBMBSRV01", "USBMBEDGE01", "USBMBEDGE02", "USBMBEDGE03"],
        "PHX": ["Ignition_ubuntu_edge"],
        "SL":  ["jso-quv-sl-ems-edge-01"],
    }

    def query_providers(provider_list):
        results = []
        for provider in provider_list:
            try:
                results += list(system.tag.query(provider, query))
            except Exception as e:
                system.util.getLogger("getAvailableTags").warn(
                    "Failed to query provider %s: %s" % (provider, str(e))
                )
        return results

    # Determine which site's providers to query based on filters[2]
    site_filter = filters[2] if len(filters) > 2 else None

    if site_filter:
        site_key = str(site_filter).upper()
        allowed_providers = site_providers.get(site_key)
        if allowed_providers is None:
            system.util.getLogger("getAvailableTags").warn(
                "Unknown site filter '%s' - no matching providers" % str(site_filter)
            )
            combined_results = []
        else:
            combined_results = query_providers(allowed_providers)
    else:
        results_BMB = query_providers(site_providers["BMB"])
        results_PHX = query_providers(site_providers["PHX"])
        results_SL  = query_providers(site_providers["SL"])
        combined_results = results_BMB + results_PHX + results_SL

    available_tags = []

    inst_mapping = {
        "HEPA-": "DP",
        "-HEPA": "DP",
        "_T_": "Temp",
        "_TEMP": "Temp",
        "_REF_": "Temp",
        "_H_": "Hum",
        "_RH": "Hum",
        "_HUM": "Hum",
        "_DP_": "DP",
        "_DP": "DP"
    }

    if deviceType_only:
        deviceTypes = []
        for tag in combined_results:
            deviceType = str(tag["fullPath"]).split('/')[0]
            deviceType = deviceType[deviceType.find(']') + 1:]
            if deviceType not in deviceTypes:
                deviceTypes.append(deviceType)
        return deviceTypes

    for tag in combined_results:
        tagPath = str(tag["fullPath"])
        if "Present_Value" not in tagPath:
            continue

        deviceType, tagName, _ = tagPath.split('/')
        provider = deviceType[deviceType.find('[') + 1: deviceType.find(']')]
        deviceType = deviceType[deviceType.find(']') + 1:]

        filter1 = filters[1] if len(filters) > 1 else None
        if filter1 is None:
            filter1 = []
        elif filter1 and not isinstance(filter1, str):
            try:
                filter1 = list(filter1)
            except Exception:
                filter1 = [str(filter1)]

        filter0 = filters[0] if len(filters) > 0 else None

        if filter0 and filter1:
            passFilter = (filter0 in tagName) and any(str(v) in tagName for v in filter1 if v)
        elif filter0 and not filter1:
            passFilter = filter0 in tagName
        elif not filter0 and filter1:
            passFilter = any(str(v) in tagName for v in filter1 if v)
        else:
            passFilter = True

        # Site filtering already applied via provider selection above,
        # but this stays as a safety net in case combined_results ever
        # contains mixed-site data (e.g. deviceType_only path is skipped here).
        if site_filter:
            site_key = str(site_filter).upper()
            allowed_providers = site_providers.get(site_key, [])
            passFilter = (provider in allowed_providers) and passFilter

        if not passFilter:
            continue

        inst_key = next((key for key in inst_mapping if key in tagPath), None)
        inst = inst_mapping.get(inst_key)

        # Drop tags that don't map to a known inst type at all
        if inst is None:
            continue

        # Optional restriction to a single inst type (e.g. "HEPA")
        if inst_filter and inst != inst_filter:
            continue

        available_tags.append([tagName, tagPath, deviceType, inst])

    headers = ["tagName", "tagPath", "deviceType", "inst"]

    return system.dataset.toDataSet(headers, available_tags)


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


def getTagSummaryData(tagPaths, startDate, endDate):
    calculations = ["Minimum", "Maximum", "SimpleAverage"]
    data = system.tag.queryTagCalculations(tagPaths, calculations, startDate, endDate)
    data = system.dataset.toPyDataSet(data)
    alms = ["HI", "HIHI", "LO", "LOLO"]

    # 10 distinct colors to be used in the report template summary pages
    colors = ["#E6194B", "#3CB44B", "#FFE119", "#4363D8", "#F58231", "#911EB4", "#42D4F4", "#F032E6", "#BFEF45", "#FABED4"]
    result = []
    for i, row in enumerate(data):
        tagname = tagPaths[i].split('/')[1]
        minVal, maxVal, avgVal = row["Minimum"], row["Maximum"], row["SimpleAverage"]
        alarmTagPath = str(tagPaths[i]).replace('Present_Value', '') + "Alarm Limits/{}_ALM_LIMIT"
        alm_limits = [system.tag.readBlocking([alarmTagPath.format(alm)])[0].value for alm in alms]
        result.append([colors[i], tagname, minVal, maxVal, avgVal] + alm_limits)

    return system.dataset.toDataSet(["color", "tagName", "min", "max", "avg"] + alms, result)


def getTagDataForTrending(tagPaths, startDate, endDate, offset, interval):
    data = system.tag.queryTagHistory(tagPaths, startDate, endDate, intervalSeconds=interval, ignoreBadQuality=False, timeout=900000, noInterpolation=True, returnSize=-1)
    colCount = data.getColumnCount()
    data = system.dataset.toPyDataSet(data)
    adjusted_times = []
    for row in data:
        adjusted_time = system.date.addHours(row[0], offset)
        adjusted_times.append(adjusted_time)

    return system.dataset.addColumn(data, colCount, adjusted_times, "t_stamp_offset", type(startDate))


def generateReportData(selectedTags, startDate, endDate, offset, interval):
    data_by_inst = {}
    inst_types = ["Temp", "Hum", "DP"]

    for inst_type, tagPaths in aggregateTagsByType(selectedTags).items():
        if tagPaths:
            data_by_inst[inst_type] = [
                getTagSummaryData(tagPaths, startDate, endDate),
                getTagDataForTrending(tagPaths, startDate, endDate, offset, interval)
            ]
        elif inst_type in inst_types:  # Check if it's a default type
            data_by_inst[inst_type] = None
    return data_by_inst

def getTagDataForTrending2(tagPaths, startDate, endDate, offset, interval):

    data = system.tag.queryTagHistory(
        paths=tagPaths,
        startDate=startDate,
        endDate=endDate,
        returnSize=-1,
        ignoreBadQuality=False,
        noInterpolation=True,
        returnQuality = True,
        timeout=900000
    )

    pyData = system.dataset.toPyDataSet(data)

    headers = list(data.getColumnNames())

    # Add new columns
    headers.append("BadQuality")
    headers.append("t_stamp_offset")

    new_rows = []

    prev_ts = None

    # Threshold to detect suspicious gaps
    # Example: 5x expected interval
    gap_threshold_sec = interval * 5

    for row in pyData:

        row_list = list(row)

        ts = row[0]

        adjusted_time = system.date.addHours(ts, offset)

        # Default = no bad quality
        bad_quality = None

        # Detect time gaps
        if prev_ts is not None:

            delta = system.date.secondsBetween(prev_ts, ts)

            if delta > gap_threshold_sec:

                # Create visible overlay band
                # Use a large constant value
                bad_quality = 999999

        prev_ts = ts

        row_list.append(bad_quality)
        row_list.append(adjusted_time)

        new_rows.append(row_list)

    return system.dataset.toDataSet(headers, new_rows)

# only for report preview when designing it
def sampleSelectedTags():

    tagName = [
        "BL_BLDG1_ML_AR_ML_LAB_DP"
    ]
    tagPath = [
        "[JSOQUVBMBSRV01]DP/BL_BLDG1_ML_AR_ML_LAB_DP/Present_Value"
    ]
    deviceType = [
        "DP"
    ]
    inst = [
        "DP"
    ]
    headers = ["tagName", "tagPath", "deviceType", "inst"]
    data = [[a, b, c, d] for a, b, c, d in zip(tagName, tagPath, deviceType, inst)]
    return system.dataset.toDataSet(headers, data)