SELECT DISTINCT Users.firstName,
  Users.lastName,
  Users.emailAddress,
  Users.phoneNumber,
  alarmGroupAssignments.emailEnabled,
  alarmGroupAssignments.smsEnabled,
  NotificationGroups.groupName
FROM Users
  INNER JOIN UserGroupAssignments ON Users.ID = UserGroupAssignments.userID
  INNER JOIN NotificationGroups ON UserGroupAssignments.groupID =
    NotificationGroups.ID
  INNER JOIN alarmGroupAssignments ON UserGroupAssignments.groupID =
    alarmGroupAssignments.groupID
WHERE NotificationGroups.groupName LIKE '%SL Facility Critical%'