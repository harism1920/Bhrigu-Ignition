SELECT DISTINCT Users.firstName, Users.lastName, Users.emailAddress, Users.phoneNumber, alarmName FROM alarmGroupAssignments 
INNER JOIN UserGroupAssignments on UserGroupAssignments.groupID = alarmGroupAssignments.groupID
INNER JOIN users on users.ID = userGroupAssignments.userID
WHERE alarmGroupAssignments.tagName =:tagName

UNION

SELECT DISTINCT Users.firstName, Users.lastName, Users.emailAddress, Users.phoneNumber, alarmName FROM alarmsAdHoc
INNER JOIN users on users.ID = alarmsAdHoc.userID
WHERE alarmsAdHoc.tagName =:tagName