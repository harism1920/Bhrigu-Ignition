DELETE FROM :tableName 
WHERE tagid = :tagId
AND
t_stamp between :before and :after;