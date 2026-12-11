-- Executar apenas em clone autorizado, SQL Server 2005+.
-- Resultados podem conter propriedade intelectual/segredos: armazenar de forma restrita.
SELECT DB_NAME() AS banco, SCHEMA_NAME(o.schema_id) AS esquema, o.name AS objeto,
       o.type_desc, o.create_date, o.modify_date, m.definition
FROM sys.objects o LEFT JOIN sys.sql_modules m ON m.object_id=o.object_id
WHERE o.is_ms_shipped=0 AND o.type IN ('P','PC','V','FN','IF','TF','TR','FS','FT')
ORDER BY o.type_desc,esquema,objeto;
SELECT SCHEMA_NAME(o.schema_id) AS esquema,o.name AS objeto,p.parameter_id,p.name,
       TYPE_NAME(p.user_type_id) AS tipo,p.max_length,p.precision,p.scale,p.is_output
FROM sys.parameters p JOIN sys.objects o ON o.object_id=p.object_id
WHERE o.is_ms_shipped=0 AND o.type IN ('P','PC','FN','IF','TF','FS','FT')
ORDER BY esquema,objeto,p.parameter_id;
