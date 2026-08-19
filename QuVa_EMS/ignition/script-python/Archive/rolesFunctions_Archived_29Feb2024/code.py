import java.util.ArrayList as ArrayList

def mapUserRoles(groups):
	roles = ArrayList()

	if "JSATONE_ENG" in groups:
		roles.add("JSATONE_ENG")
	elif "JSATONE_VIEW" in groups:
		roles.add("JSATONE_VIEW")
	elif "JSATONE_VIEW_ONLY" in groups:
		roles.add("JSATONE_VIEW")
	#elif "JSATONE_TEST" in groups:
	#		roles.add("JSATONE_VIEW")
	return roles