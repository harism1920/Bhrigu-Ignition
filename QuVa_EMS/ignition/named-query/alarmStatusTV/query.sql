SELECT Rooms.roomNum, Devices.deviceName FROM Rooms
INNER JOIN Devices ON Devices.roomID = Rooms.ID
WHERE Rooms.buildingID = :buildingID and Devices.deviceName = :tagName