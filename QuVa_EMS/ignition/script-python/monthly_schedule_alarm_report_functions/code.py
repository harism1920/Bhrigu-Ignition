def sortDatasetByTagName(ds, building):
    pds = system.dataset.toPyDataSet(ds)
    headers = list(pds.getColumnNames())
    tagIndex = headers.index("tagName")
    buildingPrefixes = {
        "B1": ["B1_", "BL_BLDG1_"],
        "B2": ["B2_"]
    }

    prefixes = buildingPrefixes.get(str(building), [])


    rows = []
    for row in pds:
        tag = str(row[tagIndex])

        if any(tag.startswith(p) for p in prefixes):
            rows.append(list(row))

    def priority(tag):
        for i, p in enumerate(prefixes):
            if tag.startswith(p):
                return i
        return len(prefixes)


    rows.sort(key=lambda r: (priority(str(r[tagIndex])), str(r[tagIndex])))

    return system.dataset.toDataSet(headers, rows)

def instrumment_sort(ds, instrumment_type):

    pds = ds #system.dataset.toPyDataSet(ds)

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


def tags(Building):
	tags = utilFunctions.alarmTags([None,'',"JSOQUVBMBSRV01"])
	tags_sorted = sortDatasetByTagName(tags,Building)
	return tags_sorted
	
def generateData(Building,instrumment):
	pyDataset = system.dataset.toPyDataSet(tags(Building))
	return instrumment_sort(pyDataset,instrumment)
	