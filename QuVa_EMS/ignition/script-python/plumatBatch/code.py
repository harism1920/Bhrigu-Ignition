def batchTags(equipmentNo):
	equipmentNo = str(equipmentNo)
	BatchID = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_1/batch_production_id")
	PlumatNo = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/Parameters.Equipment Number")
	Recipe = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_1/batch_recipe_name")
	User = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_1/batch_user")
	Bag_qty = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_1/batch_bag_qty")
	Counter_total = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_1/counter_total")
	Counter_good = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_1/counter_good")
	Counter_bad = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_1/counter_bad")
	Counter_purged = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_1/counter_purged")
	Batch_start = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_start_timestamp")
	Batch_end = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_end_timestamp")
	Batch_auto = system.tag.readBlocking("[JSOQUVBMBSRV01]FILL/PLUMAT_"+equipmentNo+"/batch_auto_timestamp")
	
	args = [PlumatNo[0].value, BatchID[0].value, Recipe[0].value, User[0].value, Bag_qty[0].value, Counter_total[0].value, Counter_good[0].value, Counter_bad[0].value, Counter_purged[0].value, Batch_start[0].value, Batch_end[0].value, Batch_auto[0].value]
	
	db = "sqldb_quv_bnb_eus_01_prod_01"
	
	system.db.runPrepUpdate("INSERT INTO plumatBatches (PlumatNo, BatchID, Recipe, Username, Bag_qty, Counter_total, Counter_good, Counter_bad, Counter_purged, Batch_start, Batch_end, Batch_auto) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", args, db)