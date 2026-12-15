import re
from user_management import *
def user_sing_up():
    name = input("Enter your Name:")
    user_name = input("Enter your USER NAME:")
    password = input("Enter your Password:")
    pattern = r"^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[@])[A-Za-z\d@]{8,}$"
    if re.match(pattern, password):
        print("Password Valid")
    else:
        print("Password Invalid")
    email = input("Enter your email:")
    if "@" in email and ".com" in email:
        print("Email Valid")
    else:
        print("Email Invalid")
    mobile = int(input("Enter your mobile number:"))
    if mobile>=10:
        print("Mobile Number Valid")
    else:
        print("Mobile Number Invalid")
    data_insert(name,user_name,password,email,mobile)

def user_sing_in():
    user_name = input("Enter your USER NAME:")
    password = input("Enter your Password:")