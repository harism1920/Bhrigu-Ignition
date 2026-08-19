
"""
	Ignition Diagnostics
"""

import system

logger = system.util.getLogger("diagnosticsLogger")

def getSession(projectFilter=""):
	"""
		return dataset avec les sessions clientes (vision,persepective,designer)
		merge data. /!\ session designer are included in vision and perspective sessions
	"""	
	
	perspective_on = True
	vision_on = False
	
	data = None
	try:
		headers = ["username","id","address","scope","uptime","project"]	
		rows = []
	
		if vision_on:
			now = system.date.now()
			if projectFilter != "":
				sessions = system.util.getSessionInfo(projectFilter)
			else:
				sessions = system.util.getSessionInfo()
			
			for session in sessions:
				username = session["username"]
				id = session["clientId"]
				address = session["address"]
				isDesigner = session["isDesigner"]
				if isDesigner:
					scope = "designer"
				else:
					scope = "vision"
				creationTime = session["creationTime"]
				uptime = system.date.secondsBetween(creationTime,now)
				uptime = formatDuration(uptime)
				project = session["project"]				
				
				# on garde les sessions "designer" de perspective
				if ((isDesigner == False) or (isDesigner and (perspective_on == False))):
					rows.append([username,id,address,scope,uptime,project])
			
		if perspective_on:
			if projectFilter != "":
				sessions = system.perspective.getSessionInfo(projectFilter)
			else:
				sessions = system.perspective.getSessionInfo()
			
			for session in sessions:
				username = session["username"]
				id = session["id"]
				address = session["clientAddress"]
				scope = session["sessionScope"]				
				uptime = session["uptime"]
				uptime = formatDuration(uptime / 1000)
				project = session["project"]
				
				rows.append([username,id,address,scope,uptime,project])
				
		data = system.dataset.toDataSet(headers, rows)	
	except:
		data = None
	return data
	
def terminateSessionPerspective(sessionId):
	global logger
	logger.info(u"TERMINATE CLIENT PERSPECTIVE : sessionId=%s" % sessionId)
	message = u"Your session has been closed remotly"
	system.perspective.closeSession(message,sessionId)

def terminateSessionVision(sessionId,projectName):
	global logger
	logger.info( u"TERMINATE CLIENT VISION : sessionId=%s" % sessionId)
		
	messageHandler="IHM_Exit"
	scope="C"
	payload = {}
	results = system.util.sendMessage(projectName,messageHandler,payload=payload,scope=scope,clientSessionId=sessionId)		

def formatDuration(seconde):
	try:
		if seconde==None:
			return "?"
			
		jour = seconde / (24*3600)
		reste = seconde % (24*3600)
		heure = reste / 3600
		reste = reste % 3600
		minute = reste / 60
		seconde = reste % 60		
		result = ""
		if jour > 1:
			result = "%d days and " % jour
		elif jour > 0:
			result = "%d day and " % jour			
		result = result + "%02d : %02d : %02d" % (heure,minute,seconde)
		return result
	except:
		return "?"
		
def requestFailover():	
	from com.inductiveautomation.ignition.gateway import IgnitionGateway
	context = IgnitionGateway.get()
	from com.inductiveautomation.ignition.gateway.redundancy.types import ActivityLevel
	context.getRedundancyManager().requestPeerActivityLevel(ActivityLevel.Active)

# expression : [default]histo_size
def getHistoSize():
	database = "histo"
	schemaName = "ref_exploit"
	clauseWhere = "table_name like '%'"	
	return getTablesSize(schemaName,clauseWhere,database)
				
def getTablesSize(schemaName,clauseWhere,database):
	"""
		getSizeTables
		tables : liste des tables
	"""	
	global logger
	path = "mysql/table_size"
	params={}		
	params["database"] = database
	params["clauseWhere"] = clauseWhere
	params["schemaName"] = schemaName
	
	print params
	
	data = runNamedQuery(path,params=params)
	
	if (data == None or data.getRowCount() == 0):
		return None
	# size in Mo
	# format in  Go or To
	headers = ["table","size_mb"]
	rows = []
	
	for row in range(data.rowCount):
		try:
			size_mb = float(data.getValueAt(row,"size_mb"))
		except:
			size_mb = 0
		size = float(size_mb)
		if size >= (1024*1024):
			size = size/(1024*1024)
			size = round(size,1)
			unite = "To"
		elif size >= 1024:
			size = size/1024
			size = round(size,1)
			unite = "Go"
		else:
			unite = "Mo"				
		size = round(size,1)
		# delete .0
		size = str(size).replace(".0","") + " " + unite
		rows.append([data.getValueAt(row,"table"),size])
		
	result = system.dataset.toDataSet(headers, rows)
	return result

def getScope():
	from com.inductiveautomation.ignition.common.model import ApplicationScope 
	try:
		scope = ApplicationScope.getGlobalScope()
		if ApplicationScope.isGateway(scope):
			# Scope Gateway
			return "G"
		elif ApplicationScope.isClient(scope):
			# Scope Client
			return "C"
		elif ApplicationScope.isDesigner(scope):
			# Scope Client
			return "D"
		else:
			return "?"
	except:		
		return "?"	

def runNamedQuery(path,params={},getKey=None):
	"""
		Wrapper function pour system.db.runNamedQuery	
		Return : result of the query		
	"""			
	scope = getScope()
	if scope=="G":
		# Scope Gateway
		project = "IgnitionDiagnostics"
		if getKey==None:
			return system.db.runNamedQuery(project,path,params)
		else:
			return system.db.runNamedQuery(project,path,params,getKey=getKey)
	else:
		# Scope Client
		if getKey==None:
			return system.db.runNamedQuery(path,params)
		else:
			return system.db.runNamedQuery(path,params,getKey=getKey)
