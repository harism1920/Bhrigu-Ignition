def sortDatasetByTagName(ds):
    pds = system.dataset.toPyDataSet(ds)
    headers = list(pds.getColumnNames())
    tagIndex = headers.index("tagName")

    rows = [list(row) for row in pds]
    rows.sort(key=lambda r: str(r[tagIndex]))

    return system.dataset.toDataSet(headers, rows)

def instrumment_sort(ds, instrumment_type):
    pds = ds
    headers = ["tagName", "tagPath", "deviceType", "inst"]
    output = []
    for row in pds:
        if str(row[3]) == str(instrumment_type):
            output.append([
                row[0],   # tagName
                row[1],   # tagPath
                row[2],   # deviceType
                row[3]    # inst
            ])
    return system.dataset.toDataSet(headers, output)

def tags():
    # FIX: removed Building parameter — fetch all tags across all buildings
    allTags  = utilFunctions.alarmTags([None, '', "JSOQUVBMBSRV01"])
    sorted_tags = sortDatasetByTagName(allTags)
    return sorted_tags

def generateData(instrumment):
    # FIX: removed Building parameter — returns all tags filtered by instrument only
    pyDataset = system.dataset.toPyDataSet(tags())
    return instrumment_sort(pyDataset, instrumment)