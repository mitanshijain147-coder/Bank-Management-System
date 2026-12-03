import json
import random
import string

class Bank:
    database = "data.json"
    data = []

    try:
        with open("data.json","r") as fs:
            data = json.loads(fs.read())

    except Exception as err:
        print(f"An error occured as {err}")

    @classmethod
    def __update(cls):
        with open("data.json", "w") as fs:
            fs.write(json.dumps(Bank.data))

    def __generate_accountno():
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special =random.choices("!@#$%^&*()", k=2)
        id = digits + alpha + special
        random.shuffle(id)
        return "".join(id)



    def CreateAccount(self):
        info = {
            "name": input("Enter your name: "),
            "age" : int(input("Enter your age:")),
            "contact" : int(input("Enter your contact:")),
            "email" : input("Enter your email ID:"),
            "pin" : int(input("Enter your Pin:")),
            "accountNo." : Bank.__generate_accountno(),
            "Balance" : 0       
        }
        if info["age"]<18 or len(str(info["pin"])) != 4:
            print("Bank account cannot be created...")
            
        else:
            print("Bank Account Created Successfully...")
            for key , value in info.items():
                print(f"{key} : {value}")
            Bank.data.append(info)
            Bank.__update()


    def depositeMoney(self):
        accountNo = input("Enter your account number:")
        pin = int(input("Enter your 4 digit pin:"))
        # user_data = [i for i in Bank.data if i["accountNo."] == accountNo and i["pin"] == pin]
        user = []
        for i in Bank.data:
            if i["accountNo."] == accountNo and i["pin"] == pin:
                user.append(i)

        if user == False:
            print("No such user exists")
        
        else:
            amount = int(input("Enter your amount:"))

            if amount>10000 or amount<0:
                print("Sorry too big amount")
            else:
                user[0]["Balance"] += amount
                Bank.__update()
                print("Money deposited successfully...")


    def WithdrawMoney(self):
            accountNo = input("Enter your account number:")
            pin = int(input("Enter your 4 digit pin:"))
            # user_data = [i for i in Bank.data if i["accountNo."] == accountNo and i["pin"] == pin]
            user = []
            for i in Bank.data:
                if i["accountNo."] == accountNo and i["pin"] == pin:
                    user.append(i)
    
            if user == False:
                print("No such user exists")
            
            else:
                amount = int(input("Enter amount to withdraw:"))
    
                if user[0]["Balance"] < amount:
                    print("Insufficient funds...")
                else:
                    user[0]["Balance"] -= amount
                    Bank.__update()
                    print("Money withdraw successfully...")

    def Showdetails(self):
            accountNo = input("Enter your account number:")
            pin = int(input("Enter your 4 digit pin:"))
            # user_data = [i for i in Bank.data if i["accountNo."] == accountNo and i["pin"] == pin]
            user = []
            for i in Bank.data:
                if i["accountNo."] == accountNo and i["pin"] == pin:
                    user.append(i)

            for key,value in user[0].items():
                print(f"{key} -> {value}")

    def UpdateDetails(self):
        accountNo = input("Enter your account number:")
        pin = int(input("Enter your 4 digit pin:"))
                            
        user = []
        for i in Bank.data:
            if i["accountNo."] == accountNo and i["pin"] == pin:
                user.append(i)

        if user == False:
            print("No such user found")

        else:
            print("You cannot update Account No. an your Balance")

            print("Fill the details you want to update and leave it empty if no change")

            new_info = {
                "name" : input("Enter your new name:"),
                "pin" : input("Enter your new pin: "),
                "age" : input("Enter your age:"),
                "email" : input("Enter your new mail:"),
                "contact" : input("Enter your new contact:")
            }

            if new_info["name"] == "":
                new_info["name"] = user[0]["name"]

            if new_info["pin"] == "":
                new_info["pin"] = user[0]["pin"]

            if new_info["age"] == "":
                new_info["age"] = user[0]["age"]

            if new_info["email"] == "":
                new_info["email"] = user[0]["email"]

            if new_info["contact"] == "":
                new_info["contact"] = user[0]["contact"]

            new_info["accountNo."] = user[0]["accountNo."]
            new_info["Balance"] = user[0]["Balance"]

            if type(new_info["pin"]) == str:
                new_info["pin"] = int(new_info["pin"])

            if type(new_info["age"]) == str:
                new_info["age"] = int(new_info["age"])
            
            if type(new_info["contact"]) == str:
                new_info["contact"] = int(new_info["contact"])

            for i in new_info:
                if new_info[i] == user[0][i]:
                    continue
                else:
                    user[0][i] = new_info[i]

            Bank.__update()
            print("Details updated successfully...")

    
    def Deleteuser(self):
        
        accountNo = input("Enter your account number:")
        pin = int(input("Enter your 4 digit pin:"))
                    
        user = []
        for i in Bank.data:
            if i["accountNo."] == accountNo and i["pin"] == pin:
                user.append(i)

        if user == False:
            print("No such user exists...")
        else:
            check = input("Do you reallywant to delete your account (Y/N) :")
            if check == "N" or check == "n":
                print("Bypassed")

            else :
                Bank.data.remove(user[0])
                Bank.__update()
                print("User deleted successfully")


                


print("Press 1 for Creating account")
print("Press 2 for Depositing money")
print("Press 3 for Withdrawing money")
print("Press 4 for showing details")
print("Press 5 for updating details")
print("Press 6 for removing records")

user = Bank()

while True:
    choice = int(input("Enter your choice:"))
    if choice == 0:
        print("Bye...")
        break
    
    if choice == 1:
        user.CreateAccount()

    if choice == 2:
        user.depositeMoney()

    if choice == 3:
        user.WithdrawMoney()

    if choice == 4:
        user.Showdetails()

    if choice == 5:
        user.UpdateDetails()

    if choice == 6:
        user.Deleteuser()
