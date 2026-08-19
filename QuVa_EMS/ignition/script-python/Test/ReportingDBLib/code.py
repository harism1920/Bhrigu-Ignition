def generateReportData(selectedTags, startDate, endDate, offset, interval, db_provider="ReportingDB"):
    data_by_inst = {}
    inst_types   = ["Temp", "Hum", "DP"]

    for inst_type, tagPaths in aggregateTagsByType(selectedTags).items():
        if tagPaths:
            data_by_inst[inst_type] = [
                getTagSummaryData(tagPaths, startDate, endDate, db_provider),
                getTagDataForTrending(tagPaths, startDate, endDate, offset, interval, db_provider)
            ]
        elif inst_type in inst_types:
            data_by_inst[inst_type] = None
    return data_by_inst
    
def getTagSummaryData(tagPaths, startDate, endDate, db_provider="ReportingDB"):
    normalizedPaths = [_normalize_path(p) for p in tagPaths]
    tagPathsCsv = ",".join(normalizedPaths)

    query = "SET NOCOUNT ON; EXEC dbo.usp_Report_EnvironmentalSummary ?, ?, ?"
    data = system.db.runPrepQuery(query, [tagPathsCsv, startDate, endDate], db_provider)

    # Build lookup: normalized tagpath -> original Ignition path (needed for readBlocking).
    # Use index 0 for tagpath — getValueAt by name silently returns null for
    # non-aliased SQL columns via Ignition JDBC.
    path_lookup = {normalizedPaths[i]: tagPaths[i] for i in range(len(tagPaths))}

    alms   = ["HI", "HIHI", "LO", "LOLO"]
    colors = ["#E6194B", "#3CB44B", "#FFE119", "#4363D8", "#F58231",
              "#911EB4", "#42D4F4", "#F032E6", "#BFEF45", "#FABED4"]
    result = []
    for i in range(data.getRowCount()):
        normalized    = data.getValueAt(i, 0)          # tagpath — index, not name
        original_path = path_lookup.get(normalized, "")
        alarmTagPath  = str(original_path).replace("Present_Value", "") + "Alarm Limits/{}_ALM_LIMIT"
        alm_limits    = [system.tag.readBlocking([alarmTagPath.format(alm)])[0].value for alm in alms]

        result.append([
            colors[i % len(colors)],
            data.getValueAt(i, "tagName"),
            data.getValueAt(i, "Minimum"),
            data.getValueAt(i, "Maximum"),
            data.getValueAt(i, "SimpleAverage"),
        ] + alm_limits)

    return system.dataset.toDataSet(["color", "tagName", "min", "max", "avg", "HI", "HIHI", "LO", "LOLO"], result)
    
    
def getTagDataForTrending(tagPaths, startDate, endDate, offset, interval, db_provider="ReportingDB"):
    normalizedPaths = [_normalize_path(p) for p in tagPaths]
    tagPathsCsv = ",".join(normalizedPaths)

    query = "SET NOCOUNT ON; EXEC dbo.usp_Report_EnvironmentalTrend ?, ?, ?, ?, ?"
    data = system.db.runPrepQuery(query, [tagPathsCsv, startDate, endDate, offset, interval], db_provider)

    # Pivot tall->wide: stored proc returns one row per (timestamp, tagpath).
    # Report template expects one row per timestamp with one column per tag.
    # Use column indices — getValueAt by name silently returns null for
    # non-aliased SQL columns via Ignition JDBC. (0=t_stamp, 1=tagpath, 3=value)
    #
    # Use ts.getTime() (ms int) as dict key — NOT the Java Timestamp object.
    # For multi-tag queries the proc returns a new Java Timestamp instance per
    # row; Jython set/dict equality can fail to match two distinct Java objects
    # representing the same instant, creating duplicate rows and a sawtooth chart.
    timestamps_seen = []
    timestamps_set  = set()
    rows_by_ts      = {}

    for i in range(data.getRowCount()):
        ts              = data.getValueAt(i, 0)
        ts_key          = long(ts.getTime())
        normalized_path = _normalize_path(data.getValueAt(i, 1))
        value           = data.getValueAt(i, 3)

        if ts_key not in timestamps_set:
            timestamps_set.add(ts_key)
            timestamps_seen.append(ts_key)
            rows_by_ts[ts_key] = {"__ts__": ts}

        rows_by_ts[ts_key][normalized_path] = value

    headers = ["t_stamp"] + list(tagPaths) + ["t_stamp_offset"]
    rows = []
    for ts_key in timestamps_seen:
        ts_data = rows_by_ts[ts_key]
        ts      = ts_data["__ts__"]
        row     = [ts]
        for i in range(len(tagPaths)):
            row.append(ts_data.get(normalizedPaths[i]))
        row.append(ts)
        rows.append(row)

    return system.dataset.toDataSet(headers, rows)
    
def sampleSelectedTags():
    tagName    = ["B2_1303_1304_DP_01"]
    tagPath    = ["[JSOQUVBMBSRV01]DP/B2_1303_1304_DP_01/Present_Value"]
    deviceType = ["DP"]
    inst       = ["DP"]
    headers = ["tagName", "tagPath", "deviceType", "inst"]
    data = [[a, b, c, d] for a, b, c, d in zip(tagName, tagPath, deviceType, inst)]
    return system.dataset.toDataSet(headers, data)
    
def aggregateTagsByType(selectedTags):
    """
    selectedTags: dataset containing tagname, tagpath, deviceType, inst
    """
    selectedTags = system.dataset.toPyDataSet(selectedTags)
    tags_by_inst = {
        "Temp": [],
        "Hum":  [],
        "DP":   []
    }
    for row in selectedTags:
        inst_type = str(row["inst"])
        if inst_type in tags_by_inst:
            tags_by_inst[inst_type].append(row["tagPath"])
    return tags_by_inst
    


def getAvailableTags(filters=[], deviceType_only=False):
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

    results_BMB = list(system.tag.query("JSOQUVBMBSRV01", query))
    results_PHX = list(system.tag.query("Ignition_ubuntu_edge", query))
    results_SL  = list(system.tag.query("jso-quv-sl-ems-edge-01", query))

    available_tags = []

    inst_mapping = {
        "_T_":   "Temp",
        "_TEMP": "Temp",
        "_REF_": "Temp",
        "_H_":   "Hum",
        "_RH":   "Hum",
        "_HUM":  "Hum",
        "_DP_":  "DP",
        "_DP":   "DP"
    }

    combined_results = results_BMB + results_PHX + results_SL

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
        provider   = deviceType[deviceType.find('[') + 1: deviceType.find(']')]
        deviceType = deviceType[deviceType.find(']') + 1:]

        filter1 = filters[1]
        if filter1 is None:
            filter1 = []
        elif filter1 and not isinstance(filter1, str):
            try:
                filter1 = list(filter1)
            except Exception:
                filter1 = [str(filter1)]

        if filters[0] and filter1:
            passFilter = (filters[0] in tagName) and any(str(v) in tagName for v in filter1 if v)
        elif filters[0] and not filter1:
            passFilter = filters[0] in tagName
        elif not filters[0] and filter1:
            passFilter = any(str(v) in tagName for v in filter1 if v)
        else:
            passFilter = True

        if filters[2]:
            passFilter = filters[2] in provider and passFilter

        if not passFilter:
            continue

        inst_key = next((key for key in inst_mapping if key in tagPath), None)
        inst = inst_mapping.get(inst_key)
        available_tags.append([tagName, tagPath, deviceType, inst])

    headers = ["tagName", "tagPath", "deviceType", "inst"]
    return system.dataset.toDataSet(headers, available_tags)
    


def _normalize_path(tagPath):
    """Strip [Provider] prefix and lowercase for reporting DB lookup.
    e.g. '[JSOQUVBMBSRV01]DP/B2_1303_DP_01/Present_Value' -> 'dp/b2_1303_dp_01/present_value'
    """
    s = str(tagPath)
    bracket_end = s.find(']')
    if bracket_end != -1:
        s = s[bracket_end + 1:]
    return s.lower()