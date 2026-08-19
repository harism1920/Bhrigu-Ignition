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
        "_T_"   : "Temp",
        "_TEMP" : "Temp",
        "_REF_" : "Temp",
        "_H_"   : "Hum",
        "_RH"   : "Hum",
        "_HUM"  : "Hum",
        "_DP_"  : "DP",
        "_DP"   : "DP"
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
        inst     = inst_mapping.get(inst_key)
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
        "Hum" : [],
        "DP"  : []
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

    colors = [
        "#E6194B", "#3CB44B", "#FFE119", "#4363D8", "#F58231",
        "#911EB4", "#42D4F4", "#F032E6", "#BFEF45", "#FABED4"
    ]
    result = []
    for i, row in enumerate(data):
        tagname                = tagPaths[i].split('/')[1]
        minVal, maxVal, avgVal = row["Minimum"], row["Maximum"], row["SimpleAverage"]
        alarmTagPath           = str(tagPaths[i]).replace('Present_Value', '') + "Alarm Limits/{}_ALM_LIMIT"
        alm_limits             = [system.tag.readBlocking([alarmTagPath.format(alm)])[0].value for alm in alms]
        result.append([colors[i], tagname, minVal, maxVal, avgVal] + alm_limits)

    return system.dataset.toDataSet(["color", "tagName", "min", "max", "avg"] + alms, result)


def getTagDataForTrending(tagPaths, startDate, endDate, offset, interval):

    ds = system.tag.queryTagHistory(
        paths=tagPaths,
        startDate=startDate,
        endDate=endDate,
        intervalSeconds=interval,
        returnFormat="Wide",
        includeQuality=True,
        timeout=900000
    )

    col_names_orig = list(ds.getColumnNames())
    tag_cols = col_names_orig[1:]

    good_cols = ["Col{}".format(i) for i in range(1, len(tag_cols)+1)]
    bad_cols  = ["Col{}_bad".format(i) for i in range(1, len(tag_cols)+1)]

    final_col_names = ["t_stamp"] + good_cols + bad_cols

    adjusted_times = []
    new_rows = []

    for r in range(ds.getRowCount()):

        raw_stamp = ds.getValueAt(r, 0)

        try:
            t_stamp_date = system.date.fromMillis(long(raw_stamp.getTime()))
        except:
            t_stamp_date = system.date.parse(
                str(raw_stamp)[:19],
                "yyyy-MM-dd HH:mm:ss"
            )

        adjusted_time = system.date.addHours(t_stamp_date, offset)
        adjusted_times.append(adjusted_time)

        good_vals = []
        bad_vals  = []

        for c in range(1, ds.getColumnCount()):

            value = ds.getValueAt(r, c)
            quality = ds.getQualityAt(r, c)

            if quality.isGood():

                # keep value in good column
                good_vals.append(value)

                # keep same value or 0 in bad column
                bad_vals.append(float('nan'))

            else:

                # keep same value in both columns
                good_vals.append(float('nan'))
                bad_vals.append(0.0)

        new_rows.append([t_stamp_date] + good_vals + bad_vals)

    new_ds = system.dataset.toDataSet(final_col_names, new_rows)

    total_cols = len(final_col_names)

    return (
        new_ds,
        tag_cols,
        system.dataset.addColumn(
            new_ds,
            total_cols,
            adjusted_times,
            "t_stamp_offset",
            type(startDate)
        )
    )


def generateReportData(selectedTags, startDate, endDate, offset, interval):
    data_by_inst = {}
    inst_types   = ["Temp", "Hum", "DP"]

    for inst_type, tagPaths in aggregateTagsByType(selectedTags).items():
        if tagPaths:
            _, tag_cols, trend_ds = getTagDataForTrending(
                tagPaths, startDate, endDate, offset, interval
            )
            data_by_inst[inst_type] = [
                getTagSummaryData(tagPaths, startDate, endDate),
                trend_ds,
                tag_cols   # original tag paths for name extraction
            ]
        elif inst_type in inst_types:
            data_by_inst[inst_type] = None

    return data_by_inst


# ── only for report preview when designing it ─────────────────────────
def sampleSelectedTags():
    tagName    = ["BL_BLDG1_ML_AR_ML_LAB_DP"]
    tagPath    = ["[JSOQUVBMBSRV01]DP/BL_BLDG1_ML_AR_ML_LAB_DP/Present_Value"]
    deviceType = ["DP"]
    inst       = ["DP"]
    headers    = ["tagName", "tagPath", "deviceType", "inst"]
    data       = [[a, b, c, d] for a, b, c, d in zip(tagName, tagPath, deviceType, inst)]
    return system.dataset.toDataSet(headers, data)