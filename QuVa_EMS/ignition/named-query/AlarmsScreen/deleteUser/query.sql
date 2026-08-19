DELETE FROM UserGroupAssignments
WHERE userID = :userId

DELETE FROM alarmsAdHoc
WHERE userID = :userId

DELETE FROM Users
WHERE id = :userId;