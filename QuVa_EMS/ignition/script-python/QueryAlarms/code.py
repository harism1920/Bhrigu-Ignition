def getPlumatPriority(alarmstring):
	return system.db.runNamedQuery(path = "plumatPriority", parameters = {'alarmString':alarmstring})