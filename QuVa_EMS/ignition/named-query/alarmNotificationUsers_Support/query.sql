SELECT 
    firstName,
    lastName,
    email
FROM 
    alarmNotificationRoster_Support
WHERE 
    limitedDeviceConnectionIDs IS NULL
    OR ',' + limitedDeviceConnectionIDs + ',' LIKE '%,' + CAST(:deviceConnectionID AS VARCHAR) + ',%'