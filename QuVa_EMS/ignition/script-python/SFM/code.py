import datetime
from collections import Counter
from java.util import TimeZone
from java.text import SimpleDateFormat
from java.util import Date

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
    td = datetime.timedelta(seconds=seconds)
    return str(td)

#Identifies transitions between running and stopped states (based on values 1 and 0) to mark batch start and end times
def getBatchTimes(batchTag, startDate, endDate):
	runningData = system.tag.queryTagHistory([batchTag], startDate, endDate, returnSize = 0)
	runningData = system.dataset.toPyDataSet(runningData)
	cols = runningData.getColumnNames()
	startTimes = []
	endTimes = []
	
	for i, row in enumerate(runningData):
		if i == 0:
			previousValue = None
			currentValue = row[cols[1]]
		else:
			previousValue = runningData.getValueAt(i-1,1)
			currentValue = row[cols[1]]
		
		if currentValue and previousValue == 0:
			startTimes.append(row[cols[0]])
		elif not currentValue and previousValue:
			if len(startTimes) > 0:
				endTimes.append(row[cols[0]])
				
	return startTimes, endTimes

#Queries lot numbers associated with batch start times.

#------------ Original code--------------------------------------
def getLotNumbers(lotNumTag, startTimes):
	lotNumbers = []
	for startTime in startTimes:
		endTime = system.date.addSeconds(startTime, 2)
		lotNum = system.tag.queryTagHistory([lotNumTag], startTime, endTime, returnSize =0).getValueAt(0,1)
		
		lotNumbers.append(lotNum)
		
	return lotNumbers
#--------------------------------------------------------------------
#def getLotNumbers(lotNumTag, startTimes):

#    lotNumbers = []

#    for startTime in startTimes:
#        ds = system.tag.queryTagHistory(
#            [lotNumTag],
#            system.date.addMinutes(startTime, -10),
#            startTime,
#            returnSize=1,
#           aggregationMode="LastValue"
#        )

#        if ds.getRowCount() > 0:
#            lotNum = ds.getValueAt(0,1)
#        else:
#            lotNum = None

#        lotNumbers.append(lotNum)

#    return lotNumbers

#Determines counts for total parts, total good, total rejects, total purged, etc. associated with batch end times.
def getPartsCount(lotNumTag, totalPartsTag, totalGoodTag, totalRejectsTag, totalPurgedTag, syringeRejectTag, visionRejectTag, capRejectTag, endTimes):
    partsData = []
    
    # Dictionary to accumulate data by lot number
    lot_data = {}
    
    for endTime in endTimes:
        startTime = system.date.addSeconds(endTime, -2)
        
        try:
            # Query each tag history
            lotNum = system.tag.queryTagHistory([lotNumTag], startTime, endTime, returnSize = 0).getValueAt(0, 1)
            parts = system.tag.queryTagHistory([totalPartsTag], startTime, endTime, returnSize = 0).getValueAt(0, 1)
            good = system.tag.queryTagHistory([totalGoodTag], startTime, endTime, returnSize = 0).getValueAt(0, 1)
            rejects = system.tag.queryTagHistory([totalRejectsTag], startTime, endTime, returnSize = 0).getValueAt(0, 1)
            purged = system.tag.queryTagHistory([totalPurgedTag], startTime, endTime, returnSize = 0).getValueAt(0, 1)
            syringe = system.tag.queryTagHistory([syringeRejectTag], startTime, endTime, returnSize = 0).getValueAt(0, 1)
            vision = system.tag.queryTagHistory([visionRejectTag], startTime, endTime, returnSize = 0).getValueAt(0, 1)
            cap = system.tag.queryTagHistory([capRejectTag], startTime, endTime, returnSize = 0).getValueAt(0, 1)
            
            # If the lot number already exists in the dictionary, update the values by adding them
            if lotNum in lot_data:
                lot_data[lotNum]['total_parts'] += parts
                lot_data[lotNum]['total_good'] += good
                lot_data[lotNum]['total_rejects'] += rejects
                lot_data[lotNum]['total_purged'] += purged
                lot_data[lotNum]['syringe_rejects'] += syringe
                lot_data[lotNum]['vision_rejects'] += vision
                lot_data[lotNum]['cap_rejects'] += cap
            else:
                # If the lot number is not in the dictionary, add it with initial values
                lot_data[lotNum] = {
                    'total_parts': parts,
                    'total_good': good,
                    'total_rejects': rejects,
                    'total_purged': purged,
                    'syringe_rejects': syringe,
                    'vision_rejects': vision,
                    'cap_rejects': cap
                }
        
        except Exception as e:
            logging.error("Error retrieving data for endTime {endTime}: {e}")
    
    # Convert the dictionary data into a list for the dataset
    for lotNum, data in lot_data.items():
        partsData.append([
            data['total_parts'],
            data['total_good'],
            data['total_rejects'],
            data['total_purged'],
            data['syringe_rejects'],
            data['vision_rejects'],
            data['cap_rejects']
        ])
    
    # Headers for the dataset
    headers = ["total parts", "total good", "total rejects", "total purged", "syringe rejects", "vision rejects", "cap rejects"]
    
    # Return the dataset
    return system.dataset.toDataSet(headers, partsData)
	
	
#matches up lot numbers, startTimes, endTimes and calculates batch duration
def generateBatchData(startTimes, endTimes, lotNumbers):
	i=0
	batchData = []
	for startTime in startTimes:
		for endTime in endTimes[i:]:
			if endTime > startTime:
				duration = system.date.secondsBetween(startTime, endTime)
				duration = convert_seconds(duration)
				completed = True
				batchData.append([lotNumbers[i], startTime, endTime, duration, completed])
				i+=1
				break
				
	#in case there is an active batch
	if len(startTimes) > len(endTimes):
		startTime = startTimes[-1]
		endTime = None
		duration = system.date.secondsBetween(startTime, system.date.now())
		duration = convert_seconds(duration)
		completed = False
		batchData.append([lotNumbers[-1],startTime, endTime, duration, completed])

	return batchData

#Orchestrates the overall process.
def getBatchData(batchTag, lotNumTag, startDate, endDate):
	startTimes, endTimes = getBatchTimes(batchTag, startDate, endDate)
	lotNumbers = getLotNumbers(lotNumTag, startTimes)
	batchData = generateBatchData(startTimes, endTimes, lotNumbers)
	
	#Handles duplicate lot numbers by consolidating their batch records.
	duplicateLotNumbers = [k for k, v in Counter(lotNumbers).items() if v >1]
	for dupLotNum in duplicateLotNumbers:
		idx = [i for i, batchDatum in enumerate(batchData) if batchDatum[0] == dupLotNum]
		startTime = batchData[idx[0]][1]
		endTime = batchData[idx[-1]][2]
		if not endTime:
			duration = system.date.secondsBetween(startTime, system.date.now())
		else:
			duration = system.date.secondsBetween(startTime, endTime)
		duration = convert_seconds(duration)
		complete = 	batchData[idx[-1]][4]
		dataToInsert = [dupLotNum, startTime, endTime, duration, complete]
		for i in range(len(idx)):
			batchData.pop(idx[0])
		batchData.insert(idx[0],dataToInsert)			
	
	headers = ["LotNum", "StartTime", "EndTime", "Duration", "Complete"]
	
	return system.dataset.toDataSet(headers, batchData)
	
# Original getData function
#Orchestrates the overall process for batches and parts.
"""def getData(batchTag, lotNumTag, startDate, endDate, totalPartsTag, totalGoodTag, totalRejectsTag, totalPurgedTag, syringeRejectTag, visionRejectTag, capRejectTag):
	
    # Get batch times and lot numbers
    startTimes, endTimes = getBatchTimes(batchTag, startDate, endDate)
    lotNumbers = getLotNumbers(lotNumTag, startTimes)
    batchData = generateBatchData(startTimes, endTimes, lotNumbers)
    
    # Create a dictionary to accumulate part counts by lot number
    lot_data = {}
    
    for endTime in endTimes:
        startTime = system.date.addSeconds(endTime, -2)
        
        try:
            # Query each tag history for parts and rejects data
            lotNum = system.tag.queryTagHistory([lotNumTag], startTime, endTime, returnSize=0).getValueAt(0, 1)
            parts = system.tag.queryTagHistory([totalPartsTag], startTime, endTime, returnSize=0).getValueAt(0, 1)
            good = system.tag.queryTagHistory([totalGoodTag], startTime, endTime, returnSize=0).getValueAt(0, 1)
            rejects = system.tag.queryTagHistory([totalRejectsTag], startTime, endTime, returnSize=0).getValueAt(0, 1)
            purged = system.tag.queryTagHistory([totalPurgedTag], startTime, endTime, returnSize=0).getValueAt(0, 1)
            syringe = system.tag.queryTagHistory([syringeRejectTag], startTime, endTime, returnSize=0).getValueAt(0, 1)
            vision = system.tag.queryTagHistory([visionRejectTag], startTime, endTime, returnSize=0).getValueAt(0, 1)
            cap = system.tag.queryTagHistory([capRejectTag], startTime, endTime, returnSize=0).getValueAt(0, 1)
            
            # If the lot number already exists in the dictionary, update the values by adding them
            if lotNum in lot_data:
                lot_data[lotNum]['total parts'] += parts
                lot_data[lotNum]['total good'] += good
                lot_data[lotNum]['total rejects'] += rejects
                lot_data[lotNum]['total purged'] += purged
                lot_data[lotNum]['syringe rejects'] += syringe
                lot_data[lotNum]['vision rejects'] += vision
                lot_data[lotNum]['cap rejects'] += cap
            else:
                # If the lot number is not in the dictionary, add it with initial values
                lot_data[lotNum] = {
                    'total parts': parts,
                    'total good': good,
                    'total rejects': rejects,
                    'total purged': purged,
                    'syringe rejects': syringe,
                    'vision rejects': vision,
                    'cap rejects': cap
                }
        
        except Exception as e:
            logging.error("Error retrieving data for endTime {endTime}: {e}")
    
    # Handles duplicate lot numbers by consolidating their batch records.
    duplicateLotNumbers = [k for k, v in Counter(lotNumbers).items() if v > 1]
    
    for dupLotNum in duplicateLotNumbers:
        idx = [i for i, batchDatum in enumerate(batchData) if batchDatum[0] == dupLotNum]
        
        # Get the startTime of the first batch and endTime of the last batch in the list
        startTime = batchData[idx[0]][1]
        endTime = batchData[idx[-1]][2]
        
        # Calculate duration based on startTime and endTime
        if not endTime:
            # If endTime is None, calculate duration up to the current time
            duration = system.date.secondsBetween(startTime, system.date.now())
        else:
            # Else, calculate the duration between the startTime and endTime
            duration = system.date.secondsBetween(startTime, endTime)
        
        # Convert seconds to appropriate time format (if needed)
        duration = convert_seconds(duration)
        
        # Take the completion status from the last batch entry
        complete = batchData[idx[-1]][4]
        
        # Create the new consolidated data entry
        dataToInsert = [dupLotNum, startTime, endTime, duration, complete]
        
        # Remove the old batch entries and insert the new consolidated entry
        for i in reversed(idx):
            batchData.pop(i)
        
        batchData.insert(idx[0], dataToInsert)

    # Prepare batch data and part counts together
    combinedData = []
    for lotNum, data in lot_data.items():
        # Find the corresponding batch data (including lots with a complete status of 0)
        correspondingBatch = next((item for item in batchData if item[0] == lotNum), None)
        if correspondingBatch:
            # Append the batch data and part counts together
            combinedData.append([
                correspondingBatch[0],  # LotNum
                correspondingBatch[1],  # StartTime
                correspondingBatch[2],  # EndTime
                correspondingBatch[3],  # Duration
                correspondingBatch[4],  # Complete
                data['total parts'],    # Total Parts
                data['total good'],     # Total Good
                data['total rejects'],  # Total Rejects
                data['total purged'],   # Total Purged
                data['syringe rejects'],# Syringe Rejects
                data['vision rejects'], # Vision Rejects
                data['cap rejects']     # Cap Rejects
            ])
    
    # Sort the combined data by StartTime in ascending order
    combinedData.sort(key=lambda x: x[1])  # Sort by StartTime (index 1) in ascending order

    # Define headers for the final dataset
    headers = ["LotNum", "StartTime", "EndTime", "Duration", "Complete", 
               "Total Parts", "Total Good", "Total Rejects", "Total Purged", 
               "Syringe Rejects", "Vision Rejects", "Cap Rejects"]
    
    # Return the combined dataset
    return system.dataset.toDataSet(headers, combinedData)"""
    
# New getData  function
def getData(batchTag, lotNumTag, startDate, endDate, 
            totalPartsTag, totalGoodTag, totalRejectsTag, 
            totalPurgedTag, syringeRejectTag, visionRejectTag, capRejectTag):

    import re
    from collections import Counter

    # -------------------------------------------------
    # Helper: validar lot de 8 dígitos exactos
    # -------------------------------------------------
    def is_valid_lot(lot):
	
	    if lot is None:
	        return False
	
	    try:
	        # Convertimos primero a string limpio
	        lot_str = str(lot).strip()
	
	        # Si viene como 12345678.0 → quitamos parte decimal si es .0
	        if "." in lot_str:
	            integer_part, decimal_part = lot_str.split(".", 1)
	
	            # Si la parte decimal no es solo ceros → inválido
	            if not set(decimal_part) <= set("0"):
	                return False
	
	            lot_str = integer_part
	
	        # Debe ser numérico
	        if not lot_str.isdigit():
	            return False
	
	        # Debe tener exactamente 8 dígitos
	        return len(lot_str) == 8
	
	    except:
	        return False


    # -------------------------------------------------
    # Helper: convertir duration string a segundos
    # Soporta:
    #   "hh:mm:ss"
    #   "x days, hh:mm:ss"
    # -------------------------------------------------
    def duration_to_seconds(duration):
        if not duration:
            return 0

        duration_str = str(duration).strip()
        days = 0

        if "day" in duration_str:
            parts = duration_str.split(",")
            days_part = parts[0]
            time_part = parts[1].strip()
            days = int(days_part.split()[0])
        else:
            time_part = duration_str

        h, m, s = [int(x) for x in time_part.split(":")]

        return days * 86400 + h * 3600 + m * 60 + s


    MAX_SECONDS = 20 * 3600  # 20 horas


    # -------------------------------------------------
    # Obtener datos base
    # -------------------------------------------------
    startTimes, endTimes = getBatchTimes(batchTag, startDate, endDate)
    lotNumbers = getLotNumbers(lotNumTag, startTimes)
    batchData = generateBatchData(startTimes, endTimes, lotNumbers)

    lot_data = {}

    # -------------------------------------------------
    # Acumular datos por lote
    # -------------------------------------------------
    for endTime in endTimes:
        startTime = system.date.addSeconds(endTime, -2)

        try:
            lotNum = system.tag.queryTagHistory(
                [lotNumTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            parts = system.tag.queryTagHistory(
                [totalPartsTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            good = system.tag.queryTagHistory(
                [totalGoodTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            rejects = system.tag.queryTagHistory(
                [totalRejectsTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            purged = system.tag.queryTagHistory(
                [totalPurgedTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            syringe = system.tag.queryTagHistory(
                [syringeRejectTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            vision = system.tag.queryTagHistory(
                [visionRejectTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            cap = system.tag.queryTagHistory(
                [capRejectTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            if lotNum in lot_data:
                lot_data[lotNum]['total parts'] += parts or 0
                lot_data[lotNum]['total good'] += good or 0
                lot_data[lotNum]['total rejects'] += rejects or 0
                lot_data[lotNum]['total purged'] += purged or 0
                lot_data[lotNum]['syringe rejects'] += syringe or 0
                lot_data[lotNum]['vision rejects'] += vision or 0
                lot_data[lotNum]['cap rejects'] += cap or 0
            else:
                lot_data[lotNum] = {
                    'total parts': parts or 0,
                    'total good': good or 0,
                    'total rejects': rejects or 0,
                    'total purged': purged or 0,
                    'syringe rejects': syringe or 0,
                    'vision rejects': vision or 0,
                    'cap rejects': cap or 0
                }

        except Exception as e:
            system.util.getLogger("BatchData").error(
                "Error retrieving data for endTime {}: {}".format(endTime, e)
            )


    # -------------------------------------------------
    # Consolidar lotes duplicados
    # -------------------------------------------------
    duplicateLotNumbers = [k for k, v in Counter(lotNumbers).items() if v > 1]

    for dupLotNum in duplicateLotNumbers:

        idx = [i for i, batchDatum in enumerate(batchData) if batchDatum[0] == dupLotNum]

        if not idx:
            continue

        startTime = batchData[idx[0]][1]
        endTime = batchData[idx[-1]][2]

        if not endTime:
            duration_seconds = system.date.secondsBetween(startTime, system.date.now())
        else:
            duration_seconds = system.date.secondsBetween(startTime, endTime)

        duration = convert_seconds(duration_seconds)
        complete = batchData[idx[-1]][4]

        dataToInsert = [dupLotNum, startTime, endTime, duration, complete]

        for i in reversed(idx):
            batchData.pop(i)

        batchData.insert(idx[0], dataToInsert)


    # -------------------------------------------------
    # Combinar datos + aplicar filtros
    # -------------------------------------------------
    combinedData = []

    for lotNum, data in lot_data.items():

        # -------- FILTRO 1: Lot válido --------
        if not is_valid_lot(lotNum):
            continue

        correspondingBatch = next(
            (item for item in batchData if item[0] == lotNum),
            None
        )

        if not correspondingBatch:
            continue

        # -------- FILTRO 2: Duration <= 20h --------
        duration_value = correspondingBatch[3]
        duration_seconds = duration_to_seconds(duration_value)

        if duration_seconds > MAX_SECONDS:
            continue

        combinedData.append([
			    correspondingBatch[0],   # LotNum
			    correspondingBatch[1],   # StartTime
			    correspondingBatch[2],   # EndTime
			    correspondingBatch[3],   # Duration
			    correspondingBatch[4],   # Complete
			    int(data['total parts'] or 0),
			    int(data['total good'] or 0),
			    int(data['total rejects'] or 0),
			    int(data['total purged'] or 0),
			    int(data['syringe rejects'] or 0),
			    int(data['vision rejects'] or 0),
			    int(data['cap rejects'] or 0)
			])


    # -------------------------------------------------
    # Ordenar por StartTime
    # -------------------------------------------------
    combinedData.sort(key=lambda x: x[1])


    headers = [
        "LotNum",
        "StartTime",
        "EndTime",
        "Duration",
        "Complete",
        "Total Parts",
        "Total Good",
        "Total Rejects",
        "Total Purged",
        "Syringe Rejects",
        "Vision Rejects",
        "Cap Rejects"
    ]

    return system.dataset.toDataSet(headers, combinedData)
    
def getTimeRunning(dataset):
    if dataset is None or dataset.getRowCount() < 2:
        return 0

    pyData = system.dataset.toPyDataSet(dataset)

    totalMillis = 0

    for i in range(dataset.getRowCount() - 1):

        estado = pyData[i][1]  # columna binaria
        t1 = pyData[i][0]      # t_stamp
        t2 = pyData[i + 1][0]

        if estado == 1:

            diff = t2.getTime() - t1.getTime()

            if diff > 0:
                totalMillis += diff

    return totalMillis / 1000.0  # segundos
    
def getTotalDuration(dataset, columnName):
    totalSegundos = 0
    rowCount = dataset.getRowCount()

    for row in range(rowCount):

        valor = dataset.getValueAt(row, columnName)

        if valor is None:
            continue

        tiempoStr = str(valor).strip()

        dias = 0

        # Caso con días
        if "day" in tiempoStr:
            
            partesDias = tiempoStr.split(",")
            
            # Extraer número de días
            diasTexto = partesDias[0].split(" ")[0]
            dias = int(diasTexto)

            tiempoStr = partesDias[1].strip()

        # Ahora procesar hh:mm:ss
        partes = tiempoStr.split(":")

        if len(partes) != 3:
            continue

        horas = int(partes[0])
        minutos = int(partes[1])
        segundos = int(partes[2])

        totalSegundos += (
            dias * 86400 +
            horas * 3600 +
            minutos * 60 +
            segundos
        )

    return totalSegundos
    
def getTotalColumn(dataset, columnName):
	total = 0
	rowCount = dataset.getRowCount()
	if rowCount > 0:
		for row in range(rowCount):
			value = dataset.getValueAt(row, columnName)
			if value is None:
				continue
			try:
				total += int(value)
			except:
				continue
	else:
		total = 0 
	return total
	
def getDataPlumatDevices(batchTag, lotNumTag, startDate, endDate, 
                         totalPartsTag, totalRejectsTag, totalPurgedTag):

    import re
    from collections import Counter

    # -------------------------------------------------
    # Helper: validar lot de 8 dígitos exactos
    # -------------------------------------------------
    def is_valid_lot(lot):
        if lot is None:
            return False
        
        lot_str = str(lot).strip()
        
        return bool(re.match(r'^\d{8}$', lot_str))


    # -------------------------------------------------
    # Helper: convertir duration string a segundos
    # Soporta:
    #   "hh:mm:ss"
    #   "x days, hh:mm:ss"
    # -------------------------------------------------
    def duration_to_seconds(duration):
        if not duration:
            return 0
        
        duration_str = str(duration).strip()
        days = 0

        if "day" in duration_str:
            parts = duration_str.split(",")
            days_part = parts[0]
            time_part = parts[1].strip()
            days = int(days_part.split()[0])
        else:
            time_part = duration_str

        h, m, s = [int(x) for x in time_part.split(":")]

        return days * 86400 + h * 3600 + m * 60 + s


    MAX_SECONDS = 20 * 3600  # 20 horas


    # -------------------------------------------------
    # Obtener datos base
    # -------------------------------------------------
    startTimes, endTimes = getBatchTimes(batchTag, startDate, endDate)
    
    lotNumbers = getLotNumbers(lotNumTag, startTimes)
    
    batchData = generateBatchData(startTimes, endTimes, lotNumbers)
    
    lot_data = {}

    # -------------------------------------------------
    # Acumular partes por lote
    # -------------------------------------------------
    for endTime in endTimes:
        startTime = system.date.addSeconds(endTime, -2)

        try:
        	
            lotNum = system.tag.queryTagHistory(
                [lotNumTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)
            print startTime, endTime,lotNum
            parts = system.tag.queryTagHistory(
                [totalPartsTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            rejects = system.tag.queryTagHistory(
                [totalRejectsTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            purged = system.tag.queryTagHistory(
                [totalPurgedTag], startTime, endTime, returnSize=0
            ).getValueAt(0, 1)

            if lotNum in lot_data:
                lot_data[lotNum]['total parts'] += parts or 0
                lot_data[lotNum]['total rejects'] += rejects or 0
                lot_data[lotNum]['total purged'] += purged or 0
            else:
                lot_data[lotNum] = {
                    'total parts': parts or 0,
                    'total rejects': rejects or 0,
                    'total purged': purged or 0
                }
            

        except Exception as e:
            system.util.getLogger("PlumatDevices").error(
                "Error retrieving data for endTime {}: {}".format(endTime, e)
            )


    # -------------------------------------------------
    # Consolidar lotes duplicados
    # -------------------------------------------------
    duplicateLotNumbers = [k for k, v in Counter(lotNumbers).items() if v > 1]
    
    for dupLotNum in duplicateLotNumbers:

        idx = [i for i, batchDatum in enumerate(batchData) if batchDatum[0] == dupLotNum]

        if not idx:
            continue

        startTime = batchData[idx[0]][1]
        endTime = batchData[idx[-1]][2]

        if not endTime:
            duration_seconds = system.date.secondsBetween(startTime, system.date.now())
        else:
            duration_seconds = system.date.secondsBetween(startTime, endTime)

        duration = convert_seconds(duration_seconds)
        complete = batchData[idx[-1]][4]

        dataToInsert = [dupLotNum, startTime, endTime, duration, complete]

        for i in reversed(idx):
            batchData.pop(i)

        batchData.insert(idx[0], dataToInsert)


    # -------------------------------------------------
    # Combinar datos + aplicar filtros
    # -------------------------------------------------
    combinedData = []
    print batchData,lot_data
    for lotNum, data in lot_data.items():

        # -------- FILTRO 1: Lot válido --------
   
        if not is_valid_lot(lotNum):
            continue

        correspondingBatch = next(
            (item for item in batchData if item[0] == lotNum),
            None
        )
        
        if not correspondingBatch:
            continue
        
        # -------- FILTRO 2: Duration <= 20h --------
        duration_value = correspondingBatch[3]
        duration_seconds = duration_to_seconds(duration_value)
        
        if duration_seconds > MAX_SECONDS:
            continue

        combinedData.append([
            correspondingBatch[0],  # LotNum
            correspondingBatch[1],  # StartTime
            correspondingBatch[2],  # EndTime
            correspondingBatch[3],  # Duration
            correspondingBatch[4],  # Complete
            data['total parts'],
            data['total rejects'],
            data['total purged']
        ])
        print combinedData


    # -------------------------------------------------
    # Ordenar por StartTime
    # -------------------------------------------------
    combinedData.sort(key=lambda x: x[1])


    headers = [
        "LotNum",
        "StartTime",
        "EndTime",
        "Duration",
        "Complete",
        "Total Parts",
        "Total Rejects",
        "Total Purged"
    ]

    return system.dataset.toDataSet(headers, combinedData)	