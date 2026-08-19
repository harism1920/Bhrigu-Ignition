SELECT DISTINCT Users.firstName, Users.lastName, Users.emailAddress, Users.phoneNumber, alarmGroupAssignments.emailEnabled, alarmGroupAssignments.smsEnabled FROM alarmGroupAssignments 
INNER JOIN UserGroupAssignments on UserGroupAssignments.groupID = alarmGroupAssignments.groupID
INNER JOIN users on users.ID = userGroupAssignments.userID
WHERE alarmGroupAssignments.alarmName = :alarmName and alarmGroupAssignments.tagName =:tagName

UNION

SELECT DISTINCT Users.firstName, Users.lastName, Users.emailAddress, Users.phoneNumber, alarmsAdHoc.emailEnabled, alarmsAdHoc.smsEnabled FROM alarmsAdHoc
INNER JOIN users on users.ID = alarmsAdHoc.userID
WHERE alarmsAdHoc.alarmName = :alarmName and alarmsAdHoc.tagName =:tagName