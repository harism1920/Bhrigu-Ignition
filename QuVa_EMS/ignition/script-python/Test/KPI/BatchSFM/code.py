import datetime
from collections import Counter
from java.util import TimeZone
from java.text import SimpleDateFormat
from java.util import Date


# ─── Utility Functions ────────────────────────────────────────────────────────

def get_offset_and_abbreviation(java_date_obj, timezone_id):
    timezone     = TimeZone.getTimeZone(timezone_id)
    offset_ms    = timezone.getOffset(java_date_obj.getTime())
    offset_hours = int(offset_ms / 3600000)
    formatter    = SimpleDateFormat("z")
    formatter.setTimeZone(timezone)
    abbreviation = formatter.format(java_date_obj)
    return offset_hours, abbreviation


def convert_seconds(seconds):
    td = datetime.timedelta(seconds=seconds)
    return str(td)


# ─── Get Lot Numbers with Start/End Times ─────────────────────────────────────

def getLotNumbers(lotNumTag, startTime, endTime):
    """
    Handles Java long values (e.g. 30052614L).
    Treats None, empty, and 0 all as blank/no-lot.
    Stores lot numbers as clean digit strings without L suffix.
    """
    lotNumbers = []
    startTimes = []
    endTimes   = []

    ds = system.tag.queryTagHistory(
        [lotNumTag], startTime, endTime, returnSize=-1
    )

    currentLot = None
    lotStart   = None

    for i in range(ds.rowCount):
        timestamp = ds.getValueAt(i, 0)
        value     = ds.getValueAt(i, 1)

        # Clean value — strip L suffix from Java long
        lot_str  = str(value).rstrip('L').strip() if value is not None else ''
        is_blank = lot_str == '' or lot_str == '0' or lot_str == 'None'

        if is_blank:
            if currentLot is not None:
                lotNumbers.append(currentLot)
                startTimes.append(lotStart)
                endTimes.append(timestamp)
                currentLot = None
                lotStart   = None
            continue

        # Transition to new lot
        if lot_str != currentLot:
            if currentLot is not None:
                lotNumbers.append(currentLot)
                startTimes.append(lotStart)
                endTimes.append(timestamp)
            currentLot = lot_str
            lotStart   = timestamp

    if currentLot is not None:
        lotNumbers.append(currentLot)
        startTimes.append(lotStart)
        endTimes.append(endTime)

    return lotNumbers, startTimes, endTimes


# ─── Counter Delta ────────────────────────────────────────────────────────────

def getCounterDelta(tag, lotStart, lotEnd):
    extendedEnd = system.date.addMinutes(lotEnd, 5)

    ds = system.tag.queryTagHistory([tag], lotStart, extendedEnd, returnSize=-1)
    if ds is None or ds.rowCount < 1:
        return 0

    values = []
    for i in range(ds.rowCount):
        v = ds.getValueAt(i, 1)
        if v is not None:
            try:
                values.append(int(v))
            except:
                continue

    if not values:
        return 0

    min_val    = min(values)
    min_idx    = values.index(min_val)
    post_reset = values[min_idx:]
    peak       = post_reset[0]

    for v in post_reset:
        if v < peak * 0.5 and peak > 10:
            break
        peak = max(peak, v)

    return peak - min_val


# ─── Generate Batch Data ──────────────────────────────────────────────────────

def generateBatchData(startTimes, endTimes, lotNumbers):
    batchData = []
    count     = min(len(startTimes), len(endTimes), len(lotNumbers))

    for i in range(count):
        startTime = startTimes[i]
        endTime   = endTimes[i]
        duration  = convert_seconds(system.date.secondsBetween(startTime, endTime))
        batchData.append([lotNumbers[i], startTime, endTime, duration, True])

    if len(startTimes) > len(endTimes):
        startTime = startTimes[-1]
        duration  = convert_seconds(system.date.secondsBetween(startTime, system.date.now()))
        batchData.append([lotNumbers[-1], startTime, None, duration, False])

    return batchData


# ─── Consolidate Duplicate Lots ───────────────────────────────────────────────

def consolidateDuplicates(batchData, lotNumbers):
    duplicateLotNumbers = [k for k, v in Counter(lotNumbers).items() if v > 1]

    for dupLotNum in duplicateLotNumbers:
        idx = [i for i, bd in enumerate(batchData) if bd[0] == dupLotNum]
        if not idx:
            continue

        startTime = batchData[idx[0]][1]
        endTime   = batchData[idx[-1]][2]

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

    return batchData


# ─── Batch Data Orchestrator (no parts) ──────────────────────────────────────

def getBatchData(lotNumTag, startDate, endDate):
    lotNumbers, startTimes, endTimes = getLotNumbers(lotNumTag, startDate, endDate)
    batchData = generateBatchData(startTimes, endTimes, lotNumbers)
    batchData = consolidateDuplicates(batchData, lotNumbers)

    headers = ["LotNum", "StartTime", "EndTime", "Duration", "Complete"]
    return system.dataset.toDataSet(headers, batchData)


# ─── Time Running ─────────────────────────────────────────────────────────────

def getTimeRunning(dataset, lotEnd=None):
    if dataset is None or dataset.getRowCount() < 2:
        return 0

    pyData      = system.dataset.toPyDataSet(dataset)
    totalMillis = 0

    for i in range(dataset.getRowCount() - 1):
        estado = pyData[i][1]
        t1     = pyData[i][0]
        t2     = pyData[i + 1][0]

        if estado == 1:
            diff = t2.getTime() - t1.getTime()
            if diff > 0:
                totalMillis += diff

    # ── Handle last row still ON ──────────────────────────────────────────────
    lastEstado = pyData[dataset.getRowCount() - 1][1]
    lastTime   = pyData[dataset.getRowCount() - 1][0]

    if lastEstado == 1:
        endTime = lotEnd if lotEnd is not None else system.date.now()
        diff    = endTime.getTime() - lastTime.getTime()
        if diff > 0:
            totalMillis += diff

    return totalMillis / 1000.0


# ─── Total Duration ───────────────────────────────────────────────────────────

def getTotalDuration(dataset, columnName):
    totalSegundos = 0

    for row in range(dataset.getRowCount()):
        valor = dataset.getValueAt(row, columnName)
        if valor is None:
            continue

        tiempoStr = str(valor).strip()
        dias = 0

        if "day" in tiempoStr:
            partesDias = tiempoStr.split(",")
            dias       = int(partesDias[0].split(" ")[0])
            tiempoStr  = partesDias[1].strip()

        partes = tiempoStr.split(":")
        if len(partes) != 3:
            continue

        totalSegundos += (
            dias * 86400          +
            int(partes[0]) * 3600 +
            int(partes[1]) * 60   +
            int(partes[2])
        )

    return totalSegundos


# ─── Total Column ─────────────────────────────────────────────────────────────

def getTotalColumn(dataset, columnName):
    total = 0
    for row in range(dataset.getRowCount()):
        value = dataset.getValueAt(row, columnName)
        if value is None:
            continue
        try:
            total += int(value)
        except:
            continue
    return total


# ─── Get SFM Data ─────────────────────────────────────────────────────────────

def getData(lotNumTag, startDate, endDate,
            totalPartsTag, totalGoodTag, totalRejectsTag,
            totalPurgedTag, syringeRejectTag, visionRejectTag, capRejectTag):

    logger     = system.util.getLogger("BatchSFM")
    NO_LOT_KEY = "NO_LOT"

    def is_valid_lot(lot):
        if lot is None:
            return False
        # Strip L suffix from Java long, must be exactly 8 digits, non-zero
        lot_str = str(lot).rstrip('L').strip()
        if not lot_str.isdigit():
            return False
        if len(lot_str) != 8:
            return False
        if int(lot_str) == 0:
            return False
        return True

    def duration_to_seconds(duration):
        if not duration:
            return 0
        duration_str = str(duration).strip()
        days = 0
        if "day" in duration_str:
            parts     = duration_str.split(",")
            days      = int(parts[0].split()[0])
            time_part = parts[1].strip()
        else:
            time_part = duration_str
        h, m, s = [int(x) for x in time_part.split(":")]
        return days * 86400 + h * 3600 + m * 60 + s

    def _total(tag):
        try:
            ds = system.tag.queryTagHistory([tag], startDate, endDate, returnSize=-1)
            if ds is None or ds.rowCount < 1:
                return 0
            vals = []
            for i in range(ds.rowCount):
                v = ds.getValueAt(i, 1)
                if v is not None:
                    try:
                        vals.append(int(v))
                    except:
                        continue
            return max(vals) - min(vals) if vals else 0
        except:
            return 0

    MAX_SECONDS = 20 * 3600

    HEADERS = [
        "LotNum", "StartTime", "EndTime", "Duration", "Complete",
        "Total Parts", "Total Good", "Total Rejects", "Total Purged",
        "Syringe Rejects", "Vision Rejects", "Cap Rejects"
    ]

    lotNumbers, startTimes, endTimes = getLotNumbers(lotNumTag, startDate, endDate)
    batchData = generateBatchData(startTimes, endTimes, lotNumbers)
    batchData = consolidateDuplicates(batchData, lotNumbers)

    # ── Case 1: No lot history at all — full window fallback ──────────────────
    if not lotNumbers:
        
        parts   = _total(totalPartsTag)
        good    = _total(totalGoodTag)
        rejects = _total(totalRejectsTag)
        purged  = _total(totalPurgedTag)
        syringe = _total(syringeRejectTag)
        vision  = _total(visionRejectTag)
        cap     = _total(capRejectTag)

        if parts > 0 or good > 0:
            dur = convert_seconds(system.date.secondsBetween(startDate, endDate))
            return system.dataset.toDataSet(HEADERS, [[
                NO_LOT_KEY, startDate, endDate, dur, True,
                int(parts), int(good), int(rejects),
                int(purged), int(syringe), int(vision), int(cap)
            ]])

        return system.dataset.toDataSet(HEADERS, [])

    # ── Case 2: Lot history exists — accumulate per segment ───────────────────
    accumulator    = {}
    noLotStartTime = None
    noLotEndTime   = None
    noLotComplete  = True

    for i in range(len(lotNumbers)):
        lotNum   = lotNumbers[i]
        lotStart = startTimes[i]
        lotEnd   = endTimes[i]

        try:
            parts   = getCounterDelta(totalPartsTag,    lotStart, lotEnd)
            good    = getCounterDelta(totalGoodTag,     lotStart, lotEnd)
            rejects = getCounterDelta(totalRejectsTag,  lotStart, lotEnd)
            purged  = getCounterDelta(totalPurgedTag,   lotStart, lotEnd)
            syringe = getCounterDelta(syringeRejectTag, lotStart, lotEnd)
            vision  = getCounterDelta(visionRejectTag,  lotStart, lotEnd)
            cap     = getCounterDelta(capRejectTag,     lotStart, lotEnd)

            key = lotNum if is_valid_lot(lotNum) else NO_LOT_KEY

            if key == NO_LOT_KEY:
                if noLotStartTime is None or lotStart < noLotStartTime:
                    noLotStartTime = lotStart
                if noLotEndTime is None or lotEnd > noLotEndTime:
                    noLotEndTime = lotEnd
                if i == len(lotNumbers) - 1:
                    noLotComplete = False

            if key in accumulator:
                accumulator[key]['total parts']      += parts
                accumulator[key]['total good']       += good
                accumulator[key]['total rejects']    += rejects
                accumulator[key]['total purged']     += purged
                accumulator[key]['syringe rejects']  += syringe
                accumulator[key]['vision rejects']   += vision
                accumulator[key]['cap rejects']      += cap
            else:
                accumulator[key] = {
                    'total parts':     parts,
                    'total good':      good,
                    'total rejects':   rejects,
                    'total purged':    purged,
                    'syringe rejects': syringe,
                    'vision rejects':  vision,
                    'cap rejects':     cap,
                }

        except Exception as e:
            logger.error("getData error for lotNum {} ({} -> {}): {}".format(
                lotNum, lotStart, lotEnd, e
            ))

    # ── Build output ──────────────────────────────────────────────────────────
    combinedData = []

    for key, data in accumulator.items():

        if key == NO_LOT_KEY:
            if (data['total parts'] or 0) == 0 and (data['total good'] or 0) == 0:
                continue

            # ── FIX: noLotEndTime can be None when the segment is still active.
            #    Fall back to now() so the Timestamp column is never None. ──────
            effective_end = noLotEndTime if noLotEndTime is not None else system.date.now()

            dur = convert_seconds(
                system.date.secondsBetween(noLotStartTime, effective_end)
            ) if noLotStartTime else "0:00:00"

            combinedData.append([
                NO_LOT_KEY,
                system.date.format(noLotStartTime, "yyyy-MM-dd HH:mm:ss"),
                system.date.format(effective_end, "yyyy-MM-dd HH:mm:ss"),
                dur,
                noLotComplete,
                int(data['total parts']     or 0),
                int(data['total good']      or 0),
                int(data['total rejects']   or 0),
                int(data['total purged']    or 0),
                int(data['syringe rejects'] or 0),
                int(data['vision rejects']  or 0),
                int(data['cap rejects']     or 0),
            ])
            continue
            print combinedData
        correspondingBatch = next(
            (item for item in batchData if item[0] == key), None
        )
        if not correspondingBatch:
            continue

        if duration_to_seconds(correspondingBatch[3]) > MAX_SECONDS:
            continue

        # EndTime (index 2) is None when the lot is still in progress
        batch_end = correspondingBatch[1] if correspondingBatch[1] is not None else system.date.now()
        
        try:
			
			combinedData.append([
	            correspondingBatch[0],
	            system.date.format(correspondingBatch[1], "yyyy-MM-dd HH:mm:ss"),
	            system.date.format(correspondingBatch[2], "yyyy-MM-dd HH:mm:ss"),
	            correspondingBatch[3],
	            correspondingBatch[4],
	            int(data['total parts']     or 0),
	            int(data['total good']      or 0),
	            int(data['total rejects']   or 0),
	            int(data['total purged']    or 0),
	            int(data['syringe rejects'] or 0),
	            int(data['vision rejects']  or 0),
	            int(data['cap rejects']     or 0),
	        ])
	        
        except:
	    	pass

    combinedData.sort(key=lambda x: x[1])

    

    return system.dataset.toDataSet(HEADERS, combinedData)