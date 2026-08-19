from java.util import TimeZone
from java.text import SimpleDateFormat
from datetime import timedelta

def get_offset_and_abbreviation(java_date_obj, timezone_id):
    """
    Calculates the offset from UTC and timezone abbreviation for a 
    given Java Date object and timezone ID.

    Args:
        java_date_obj (java.util.Date): The Java Date object.
        timezone_id (str): The timezone ID (e.g., "America/Los_Angeles")

    Returns:
        tuple: 
            * offset_hours (int): Hours offset from UTC
            * abbreviation (str): Timezone abbreviation 
    """

    timezone = TimeZone.getTimeZone(timezone_id)

    # Get offset considering Daylight Saving Time if applicable
    offset_ms = timezone.getOffset(java_date_obj.getTime())  # Use .getTime() 
    offset_hours = int(offset_ms / (3600000)) 

    # Get timezone abbreviation
    formatter = SimpleDateFormat("z")
    formatter.setTimeZone(timezone)
    abbreviation = formatter.format(java_date_obj)

    return offset_hours, abbreviation
    
#format seconds to "days, hours:minutes:seconds".
def convert_seconds(seconds):
    td = timedelta(seconds=seconds)

    # Extract days, hours, minutes, seconds
    days = td.days
    hours, remainder = divmod(td.seconds, 3600)
    minutes, seconds = divmod(remainder, 60)

    # Format the string with leading zeros
    if days:
    	return "{} days, {:02d}:{:02d}:{:02d}".format(days, hours, minutes, seconds)
    else:
    	return "{:02d}:{:02d}:{:02d}".format(hours, minutes, seconds)

#used to determine start and end times for 'most recent' option for report span
def calcReportDates(timeAmount, timeUnit):
	time_unit_map = {
		    "minutes": system.date.addMinutes,
		    "hours": system.date.addHours,
		    "days": system.date.addDays,
		    "weeks": system.date.addWeeks,
		}
	
	addTimeFunc = time_unit_map.get(timeUnit)
	endDate = system.date.now()
	startDate = addTimeFunc(endDate, -timeAmount)
	return startDate, endDate
	
def alarmTags(filters=[]):

    query = {
        "options": {
            "includeUdtMembers": True,
            "includeUdtDefinitions": False
        },
        "condition": {
            "attributes": {
                "values": [
                    "alarm"
                ],
                "requireAll": True
            }
        },
        "returnProperties": [
            "tagType",
            "quality"
        ]
    }

    results_BMB = list(system.tag.query("JSOQUVBMBSRV01", query))
    results_PHX = list(system.tag.query("Ignition_ubuntu_edge", query))
    results_SL = list(system.tag.query("jso-quv-sl-ems-edge-01", query))
    results_SFM1 = list(system.tag.query("USBMBEDGE01", query))
    results_SFM2 = list(system.tag.query("USBMBEDGE02", query))
    results_SFM3 = list(system.tag.query("USBMBEDGE03", query))

    combined_results = results_BMB + results_PHX + results_SL + results_SFM1 + results_SFM2 + results_SFM3

    inst_mapping = {
        "_T_": "Temp",
        "_TEMP": "Temp",
        "_REF": "Temp",
        "_H_": "Hum",
        "_HUM": "Hum",
        "_RH": "Hum",
        "_DP_": "DP",
        "_DP": "DP",
        "HEPA": "DP"
    }

    available_tags = []
    for tag in combined_results:
        tagPath = str(tag["fullPath"])
        if "/Present_Value" not in tagPath or "NJ_SFM" in tagPath:
            #deviceType = "N/A"
            #tagName = tagPath
            continue
        else:
            deviceType, tagName, _ = tagPath.split('/')
            provider = deviceType[deviceType.find('[') + 1: deviceType.find(']')]
            deviceType = deviceType[deviceType.find(']') + 1:]

        # Explicitly handle filters[1] == None to mean no filter (empty list)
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

        inst = inst_mapping.get(next((key for key in inst_mapping if key in tagPath), None))
        available_tags.append([tagName, tagPath, deviceType, inst])

    headers = ["tagName", "tagPath", "deviceType", "inst"]

    return system.dataset.toDataSet(headers, available_tags)
	
def split_after_Slashes(tagPath, numSlashes):
	parts = tagPath.split("/")
	
	if (len(parts) > numSlashes):
		return "/".join(parts[:numSlashes])
	
	return tagPath
def normalizeSelectedTags(selectedTags):
	if hasattr(selectedTags, "getRowCount"):
		pds = system.dataset.toPyDataSet(selectedTags)
		return [str(row["tagName"]) for row in pds]
	elif isinstance(selectedTags, list):
		return selectedTags
	elif selectedTags is None:
		return []
	return []

def sourcepath(selectedTags):
	tags = normalizeSelectedTags(selectedTags)

	if not tags:
		return ""

	sourcePatterns = []
	for tagPath in tags:
		path = str(tagPath)
		if "]" in path:
			path = path.split("]", 1)[1]
		path = path.lstrip("/")
		sourcePatterns.append("*" + path + "*")

	return ", ".join(sourcePatterns)