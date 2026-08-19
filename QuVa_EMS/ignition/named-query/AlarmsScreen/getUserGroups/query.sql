SELECT NotificationGroups.groupName, NotificationGroups.id FROM NotificationGroups
INNER JOIN UserGroupAssignments ON NotificationGroups.id = UserGroupAssignments.groupId
WHERE UserGroupAssignments.userId = :userId