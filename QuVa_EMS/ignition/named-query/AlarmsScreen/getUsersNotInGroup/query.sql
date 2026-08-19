SELECT Users.firstName, Users.lastName, Users.ID as userId, 0 AS userInGroup FROM Users
LEFT JOIN UserGroupAssignments ON UserGroupAssignments.userId = Users.id and UserGroupAssignments.groupId = :groupId
WHERE UserGroupAssignments.groupId is NULL