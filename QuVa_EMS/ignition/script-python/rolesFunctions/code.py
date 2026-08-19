import java.util.ArrayList as ArrayList

def mapUserRoles(groups, email):
	roles = ArrayList()

	if "JSATONE_ADMIN" in groups and "jsatautomation.com" in email.lower():
		roles.add("JSATONE_ADMIN")
	
	if "JSATONE_ENG" in groups:
		roles.add("JSATONE_ENG")
	elif "JSATONE_OPR" in groups:
		roles.add("JSATONE_OPR")
	elif "JSATONE_VIEW_ONLY" in groups:
		roles.add("JSATONE_VIEW_ONLY")
	elif "JSATONE_KIOSK" in groups:
		roles.add("JSATONE_KIOSK")
	return roles