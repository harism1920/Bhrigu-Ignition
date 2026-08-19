SELECT Device_Connection.deviceConnectionName,
  Device_Connection.remoteGateway,
  Device_Connection.remoteGatewayBackup,
  Sites.siteName,
  Controllers.controllerName,
  Controllers.controllerModel,
  Device_Connection.driverName
FROM Device_Connection
  LEFT OUTER JOIN Sites ON Sites.ID = Device_Connection.siteID
  LEFT OUTER JOIN Controllers ON Device_Connection.controllerID = Controllers.ID