def getAvailableTags(filters=[]):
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
            "valueSource": "opc",
            "quality": "good"
        },
        "returnProperties": [
            "tagType",
            "quality"
        ]
    }
    
    results = list(system.tag.query("JSOQUVBMBSRV01", query))
    
    available_tags = []
    
    alms = ["HIHI", "HI", "LO", "LOLO"]
    
    inst_mapping = {
        "_T_": "Temp",
        "_TEMP": "Temp",
        "_H_": "Hum",
        "_RH": "Hum",
        "_DP_": "DP",
        "_DP": "DP"
    }
    
    combined_results = results
    alarm_paths_by_tag = {}  # Dictionary to store all alarm paths for each tag
    
    # First loop: Collect all alarm paths and general tag information
    for tag in combined_results:
        tagPath = str(tag["fullPath"])
        alarmEvalPath = tagPath + ".AlarmEvalEnabled"
        histPath = tagPath + ".HistoryEnabled"
        RVRSpath = tagPath + "/Alarms/RVRS.Enabled"
        RVRSthresh = tagPath + "/Alarms/RVRS.SetpointA"
       
        RVRSdelayPath = tagPath.replace('Present_Value', '') + "Alarm Delays/RVRS_DELAY"
        roomPath = tagPath.replace('Present_Value', '') + "Parameters.Area"
        plcPath = tagPath.replace('Present_Value', '') + "Parameters.PLC"
        resPath = tagPath + ".FormatString"
        engunitPath = tagPath + ".EngUnit"
        sampleratePath = tagPath + ".HistorySampleRate"
        
        if "Present_Value" not in tagPath:
            continue
        
        deviceType, tagName, _ = tagPath.split('/')
        deviceType = deviceType[deviceType.find(']')+1:]
        
        # Apply filters from text search and area dropdown
        if filters[0] and filters[1]:
            if filters[1] == "B1":
                passFilter = filters[0] in tagName and (filters[1] in tagName or "BLDG1" in tagName)
            else:
                passFilter = filters[0] in tagName and filters[1] in tagName
        
        elif filters[0] and not filters[1]:
            passFilter = filters[0] in tagName
            
        elif not filters[0] and filters[1]:
            if filters[1] == "B1":
                passFilter = filters[1] in tagName or "BLDG1" in tagName
            else:
                passFilter = filters[1] in tagName
        elif not filters[0] and not filters[1]:
            passFilter = True
        
        if not passFilter:
            continue
        
        inst = inst_mapping.get(next((key for key in inst_mapping if key in tagPath), None))
        read_paths = [histPath, alarmEvalPath, RVRSpath, RVRSthresh, RVRSdelayPath, roomPath, plcPath, resPath, engunitPath, sampleratePath]
        
        # Collect alarm limit, delay, and bit paths into an array
        alarm_paths = []
        for alm in alms:
            limPath = tagPath.replace('Present_Value', '') + "Alarm Limits/" + alm + "_ALM_LIMIT"
            delayPath = tagPath.replace('Present_Value', '') + "Alarm Delays/" + alm + "_DELAY"
            bitPath = tagPath + "/Alarms/" + alm + ".Enabled"
            priorityPath = tagPath + "/Alarms/" + alm + ".Priority"
            
            alarm_paths.append(limPath)
            alarm_paths.append(delayPath)
            alarm_paths.append(bitPath)
            alarm_paths.append(priorityPath)
    
        alarm_paths_by_tag[tagName] = alarm_paths  # Store alarm paths by tag name
    
        # Store other tag information (no read blocking read yet)
        available_tags.append({
            'tagName': tagName,
            'inst': inst,
            'read_paths': read_paths,
            'alarm_paths': alarm_paths
        })
    
    # Second loop: Perform readBlocking for each tag individually
    for tag_info in available_tags:
        tagName = tag_info['tagName']
        read_paths = tag_info['read_paths']
        alarm_paths = alarm_paths_by_tag[tagName]
    
        # Only proceed with readBlocking if the tag has valid OPC paths
        if not any(system.tag.exists(path) for path in read_paths):
            # If no valid OPC path exists for the tag, skip this tag and assign None
            tag_info['hist_enabled'] = None
            tag_info['eval_enabled'] = None
            tag_info['RVRS'] = None
            tag_info['RVRSsetpoint'] = None
            tag_info['RVRSdelay'] = None
            tag_info['roomPath'] = None
            tag_info['plcPath'] = None
            tag_info['resPath'] = None
            tag_info['engunitPath'] = None
            tag_info['samplerate'] = None
            
            tag_info['alarm_limits'] = [None] * len(alms)
            tag_info['alarm_delays'] = [None] * len(alms)
            tag_info['alarm_bits'] = [None] * len(alms)
            tag_info['alarm_priorities'] = [None] * len(alms)
            
            continue
        
        print("before 1st read")
        
        # First read blocking: tag properties (history, eval, RVRS, RVRS setpoint, etc)
        tag_values = system.tag.readBlocking(read_paths)
        hist_enabled = tag_values[0].value
        eval_enabled = tag_values[1].value
        RVRS_enabled = tag_values[2].value
        RVRSsetpoint = tag_values[3].value
        RVRSdelay = tag_values[4].value
        room_value = tag_values[5].value
        plc_value = tag_values[6].value
        res_value = tag_values[7].value
        engunit_value = tag_values[8].value
        samplerate_value = tag_values[9].value
        
        
        print("after 1st read")
        
        # Second read blocking: alarm details (limits, delays, bits)
        print("before 2nd read")
        alarm_values = system.tag.readBlocking(alarm_paths)
        print("after 2nd read")
        
        alarm_limits = []
        alarm_delays = []
        alarm_bits = []
        alarm_priorities = []
        
        # Iterate through each alarm type (HIHI, HI, LO, LOLO) and append to dataset
        for i in range(len(alms)):
            try:
                lim = alarm_values[i*4].value  # Limit value (0, 4, 8...)
                delay = alarm_values[i*4 + 1].value  # Delay value (1, 5, 9...)
                bit = alarm_values[i*4 + 2].value  # Enabled status (2, 6, 10...)
                priority = alarm_values[i*4 + 3].value  # Priority (3, 7, 11...)
        
                # Ensure the data is valid, otherwise set to None
                lim = lim if isinstance(lim, (int, float)) else None
                delay = delay if isinstance(delay, (int, float)) else None
                bit = bit if isinstance(bit, bool) else None
                #priority = priority if isinstance(priority, str) else None
            except IndexError:
                lim, delay, bit = None, None, None  # Default to None if out of bounds
        
            alarm_limits.append(lim)
            alarm_delays.append(delay)
            alarm_bits.append(bit)
            alarm_priorities.append(priority)
        
        # Cast alarm bits data to boolean
        alarm_bits = [bool(eval_enabled * bit) if bit is not None else None for bit in alarm_bits]
        
        # Update available_tags dataset with the full tag info
        tag_info['hist_enabled'] = hist_enabled
        tag_info['eval_enabled'] = eval_enabled
        tag_info['RVRS'] = RVRS_enabled
        tag_info['RVRSsetpoint'] = RVRSsetpoint
        tag_info['RVRSdelay'] = RVRSdelay
        tag_info['Room'] = room_value
        tag_info['PLC'] = plc_value
        tag_info['Resolution'] = res_value
        tag_info['Eng Unit'] = engunit_value
        tag_info['samplerate'] = samplerate_value
        
        tag_info['alarm_limits'] = alarm_limits
        tag_info['alarm_delays'] = alarm_delays
        tag_info['alarm_bits'] = alarm_bits
        tag_info['alarm_priorities'] = alarm_priorities
    
    # Format the final dataset to return
    formatted_tags = []
    for tag_info in available_tags:
        formatted_tags.append([
            tag_info['tagName'], tag_info['inst'], tag_info['hist_enabled'], 
            tag_info['eval_enabled'], tag_info['RVRS'], tag_info['RVRSsetpoint'], tag_info['RVRSdelay'], tag_info['Room'],
            tag_info['PLC'], tag_info['Resolution'], tag_info['Eng Unit'], tag_info['samplerate']] + 
            tag_info['alarm_limits'] + tag_info['alarm_delays'] + tag_info['alarm_bits'] + tag_info['alarm_priorities']
        )
    
    # Headers for the dataset
    headers = ["tagName", "inst", "History Enabled", "Alarms Enabled", "RVRS Enabled", "RVRS Setpoint", 'RVRS Delay', 'Room', 'PLC', 
               "Resolution", "Eng Unit", "Sample Rate",
               "HIHI", "HI", "LO", "LOLO", "HIHI Delay", "HI Delay", "LO Delay", "LOLO Delay", "HIHI Enabled", "HI Enabled", 
               "LO Enabled", "LOLO Enabled", "HIHI Priority", "HI Priority", "LO Priority", "LOLO Priority"]
    
    return system.dataset.toDataSet(headers, formatted_tags)