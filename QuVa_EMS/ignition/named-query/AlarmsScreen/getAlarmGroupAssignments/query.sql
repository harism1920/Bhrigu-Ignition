SELECT *, 0 AS adHoc FROM alarmGroupAssignments
WHERE groupId = :groupId
ORDER BY tagName Asc