SELECT DISTINCT 
    Users.firstName,
    Users.lastName,
    Users.emailAddress,
    Users.phoneNumber,
    CAST(alarmGroupAssignments.emailEnabled AS INTEGER) AS emailEnabled,
    CAST(alarmGroupAssignments.smsEnabled   AS INTEGER) AS smsEnabled
FROM alarmGroupAssignments
INNER JOIN UserGroupAssignments 
    ON UserGroupAssignments.groupID = alarmGroupAssignments.groupID
INNER JOIN Users 
    ON Users.ID = UserGroupAssignments.userID
WHERE alarmGroupAssignments.alarmName = :alarmName
  AND alarmGroupAssignments.tagName   = :tagName

UNION

SELECT DISTINCT 
    Users.firstName,
    Users.lastName,
    Users.emailAddress,
    Users.phoneNumber,
    CAST(alarmsAdHoc.emailEnabled AS INTEGER) AS emailEnabled,
    CAST(alarmsAdHoc.smsEnabled   AS INTEGER) AS smsEnabled
FROM alarmsAdHoc
INNER JOIN Users 
    ON Users.ID = alarmsAdHoc.userID
WHERE alarmsAdHoc.alarmName = :alarmName
  AND alarmsAdHoc.tagName   = :tagName
