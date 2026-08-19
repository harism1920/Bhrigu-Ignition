SELECT Users.firstName, Users.lastName, users.id AS userId, 1 AS userInGroup FROM Users
INNER JOIN UserGroupAssignments ON Users.Id = UserGroupAssignments.userId and UserGroupAssignments.groupId = :groupId
ORDER BY Users.firstName ASC