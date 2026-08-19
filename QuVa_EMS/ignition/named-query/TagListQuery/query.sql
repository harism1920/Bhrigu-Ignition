
IF  NOT EXISTS (SELECT * FROM sys.objects 
WHERE object_id = OBJECT_ID(N'[dbo].[viewList]') AND type in (N'U'))

BEGIN
CREATE TABLE [dbo].[viewList](
	[viewID] INTEGER IDENTITY(1,1) PRIMARY KEY,
    [viewName] varchar(220)
   );
END;

IF  NOT EXISTS (SELECT * FROM sys.objects 
WHERE object_id = OBJECT_ID(N'[dbo].[tagViewList]') AND type in (N'U'))

BEGIN
CREATE TABLE [dbo].[tagViewList](
	[tagID] INTEGER IDENTITY(1,1) PRIMARY KEY,
    [tagName] varchar(220),
    [viewID] INTEGER FOREIGN KEY REFERENCES viewList(viewID),
    [systemName] varchar(220)
    );
END;

INSERT INTO viewList (viewName)
SELECT :view
WHERE NOT EXISTS ( SELECT * FROM viewList
					WHERE viewName = :view);
					
INSERT INTO tagViewList (tagName,viewID,systemName)
SELECT :tag,(SELECT viewID FROM viewList WHERE viewName = :view),:system
WHERE NOT EXISTS ( SELECT * FROM tagViewList
					WHERE tagName = :tag and viewID = (SELECT viewID FROM viewList WHERE viewName = :view));



SELECT * FROM tagViewList;