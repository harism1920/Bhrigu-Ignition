import datetime
from collections import Counter
from java.util import TimeZone
from java.text import SimpleDateFormat
from java.util import Date

# ─── Utility Functions ────────────────────────────────────────────────────────

def get_offset_and_abbreviation(java_date_obj, timezone_id):
    timezone = TimeZone.getTimeZone(timezone_id)
    offset_ms = timezone.getOffset(java_date_obj.getTime())
    offset_hours = int(offset_ms / 3600000)
    formatter = SimpleDateFormat("z")
    formatter.setTimeZone(timezone)
    abbreviation = formatter.format(java_date_obj)
    return offset_hours, abbreviation


def convert_seconds(seconds):
    td = datetime.timedelta(seconds=seconds)
    return str(td)


# ─── Get Lot Numbers with Start/End Times ─────────────────────────────────────

def getLotNumbers(lotNumTag, startTime, endTime):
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

        if value is None or str(value).strip() == '':
            if currentLot is not None:
                lotNumbers.append(currentLot)
                startTimes.append(lotStart)
                endTimes.append(timestamp)
                currentLot = None
                lotStart   = None
            continue

        if value != currentLot:
            if currentLot is not None:
                lotNumbers.append(currentLot)
                startTimes.append(lotStart)
                endTimes.append(timestamp)
            currentLot = value
            lotStart   = timestamp

    if currentLot is not None:
        lotNumbers.append(currentLot)
        startTimes.append(lotStart)
        endTimes.append(endTime)

    return lotNumbers, startTimes, endTimes


# ─── Counter Delta ────────────────────────────────────────────────────────────

def getCounterDelta(tag, lotStart, lotEnd):
    """
    Counters reset to 0 at batch start and count up.
    Extends the query window by 5 minutes past lotEnd to capture
    the true peak before the next batch resets the counter.
    Finds the reset point (min value), then takes the max after
    that point — stopping if another reset is detected.
    """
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

    # Find the reset point (minimum value — where counter zeroed)
    min_val = min(values)
    min_idx = values.index(min_val)

    # Walk values after reset, tracking peak
    # Stop if another reset is detected (value drops to less than 50% of peak)
    post_reset = values[min_idx:]
    peak = post_reset[0]
    for v in post_reset:
        if v < peak * 0.5 and peak > 10:
            break
        peak = max(peak, v)

    return peak - min_val


# ─── Generate Batch Data ──────────────────────────────────────────────────────

def generateBatchData(startTimes, endTimes, lotNumbers):
    batchData = []
    count = min(len(startTimes), len(endTimes), len(lotNumbers))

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


# ─── Orchestrator ─────────────────────────────────────────────────────────────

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


# ─── Get Plumat Device Data ───────────────────────────────────────────────────

def getDataPlumatDevices(lotNumTag, startDate, endDate,
                         totalPartsTag, totalRejectsTag, totalPurgedTag):

    import re

    logger = system.util.getLogger("PlumatDevices")

    def is_valid_lot(lot):
        if lot is None:
            return False
        return bool(re.match(r'^\d{8}$', str(lot).strip()))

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

    MAX_SECONDS = 20 * 3600

    lotNumbers, startTimes, endTimes = getLotNumbers(lotNumTag, startDate, endDate)
    batchData = generateBatchData(startTimes, endTimes, lotNumbers)
    batchData = consolidateDuplicates(batchData, lotNumbers)

    accumulator = {}

    for i in range(len(lotNumbers)):
        lotNum   = lotNumbers[i]
        lotStart = startTimes[i]
        lotEnd   = endTimes[i]

        try:
            parts   = getCounterDelta(totalPartsTag,   lotStart, lotEnd)
            rejects = getCounterDelta(totalRejectsTag, lotStart, lotEnd)
            purged  = getCounterDelta(totalPurgedTag,  lotStart, lotEnd)

            if lotNum in accumulator:
                accumulator[lotNum]['total parts']   += parts
                accumulator[lotNum]['total rejects'] += rejects
                accumulator[lotNum]['total purged']  += purged
            else:
                accumulator[lotNum] = {
                    'total parts':   parts,
                    'total rejects': rejects,
                    'total purged':  purged,
                }

        except Exception as e:
            logger.error("Error for lotNum {} ({} -> {}): {}".format(
                lotNum, lotStart, lotEnd, e
            ))

    combinedData = []

    for lotNum, data in accumulator.items():
        if not is_valid_lot(lotNum):
            continue

        correspondingBatch = next(
            (item for item in batchData if item[0] == lotNum), None
        )
        if not correspondingBatch:
            continue

        if duration_to_seconds(correspondingBatch[3]) > MAX_SECONDS:
            continue
        # EndTime (index 2) is None when the lot is still in progress
        batch_end = correspondingBatch[2] if correspondingBatch[2] is not None else system.date.now()
        print correspondingBatch[3]
        combinedData.append([
            correspondingBatch[0],
            system.date.format(correspondingBatch[1], "yyyy-MM-dd HH:mm:ss"),
            system.date.format(correspondingBatch[2], "yyyy-MM-dd HH:mm:ss"),
            correspondingBatch[3],
            correspondingBatch[4],
            data['total parts'],
            data['total rejects'],
            data['total purged'],
        ])

    combinedData.sort(key=lambda x: x[1])

    headers = ["LotNum", "StartTime", "EndTime", "Duration", "Complete",
               "Total Parts", "Total Rejects", "Total Purged"]

    return system.dataset.toDataSet(headers, combinedData)