SELECT DISTINCT
    Users.phoneNumber
FROM Users
INNER JOIN UserGroupAssignments
    ON Users.ID = UserGroupAssignments.userID
INNER JOIN NotificationGroups
    ON UserGroupAssignments.groupID = NotificationGroups.ID
INNER JOIN alarmGroupAssignments
    ON UserGroupAssignments.groupID = alarmGroupAssignments.groupID
WHERE NotificationGroups.groupName LIKE '%SL Facility Critical%'
  AND Users.firstName IS NOT NULL
  AND Users.lastName IS NOT NULL
  AND Users.emailAddress IS NOT NULL
  AND Users.phoneNumber IS NOT NULL;