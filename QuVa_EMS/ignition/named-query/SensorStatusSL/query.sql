SELECT NotificationGroups.groupName,
  UserGroupAssignments.groupID,
  UserGroupAssignments.userID,
  NotificationGroups.ID
FROM UserGroupAssignments
  INNER JOIN NotificationGroups ON NotificationGroups.ID =
    UserGroupAssignments.userID