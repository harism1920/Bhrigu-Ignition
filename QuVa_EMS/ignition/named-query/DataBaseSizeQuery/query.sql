SELECT
	max_size * 8 / 1024 /1024 AS 'size'
FROM sys.database_files
WHERE name = 'data_0';
	