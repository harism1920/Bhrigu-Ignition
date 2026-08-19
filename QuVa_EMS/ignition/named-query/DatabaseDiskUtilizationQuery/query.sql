SELECT
	size * 8.0 / 1024 / 1024 / (max_size * 8 / 1024 /1024) * 100 AS 'Utilization'
FROM sys.database_files
WHERE name = 'data_0';
	