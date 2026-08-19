DELETE FROM alarmGroupAssignments
WHERE groupId = :groupId

DELETE FROM UserGroupAssignments
WHERE groupId = :groupId

DELETE FROM NotificationGroups
WHERE id = :groupId;
