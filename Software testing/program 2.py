import re

def validate_email(email):
    # Regular expression for email validation
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    if re.fullmatch(pattern, email):
        return True
    return False

# Get email from the user
email = input("Enter your email address: ")

# Validate the email
if validate_email(email):
    print("Valid Email Address")
else:
    print("Invalid Email Address")