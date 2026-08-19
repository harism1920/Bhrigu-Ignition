SELECT DISTINCT
    Users.phoneNumber
FROM Users
INNER JOIN UserGroupAssignments
    ON Users.ID = UserGroupAssignments.userID
INNER JOIN NotificationGroups
    ON UserGroupAssignments.groupID = NotificationGroups.ID
INNER JOIN alarmGroupAssignments
    ON UserGroupAssignments.groupID = alarmGroupAssignments.groupID
WHERE Users.ID = 45;