def validateUserInput(value, inputType):
	import re
	#value: string 
	#inputType: string, email or phone
	#Takes in a user input and returns a boolean 
	emailRegex = '^[a-zA-Z0-9_.±]+@[a-zA-Z0-9-]+.[a-zA-Z0-9-.]+$'
	phoneNumberRegex = '^[\+]?[(]?[0-9]{3}[)]?[-\s\.]?[0-9]{3}[-\s\.]?[0-9]{4,6}$'
	
	if inputType.lower() == "email":
		return False if re.search(emailRegex, value) is None else True
	elif inputType.lower() == "phone":
		return False if re.search(phoneNumberRegex, value) is None else True
	else:
		return
	