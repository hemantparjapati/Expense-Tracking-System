#file used to interact with mysql databasen using mqsql.connetor
"""
C:- create (insert record)
R: Read (fetch record)
U: Update (Modify record)
D: Delete(remove record)
"""

import mysql.connector
from contextlib import contextmanager
import logging
from logging_setup import setup_logging
#create a custom logger
logger=setup_logging('database_helper')

#configure the custom logger
logger.setLevel(logging.DEBUG)
file_handler = logging.FileHandler('database_helper.log')
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)


@contextmanager  #automaticaly close connection after use
def get_db_cursor(commit=True):
    connection = mysql.connector.connect( #connect krdia
        host="localhost",
        user="root",
        password="root",
        database="expense_manager",
    )
    if connection.is_connected():
        print("Connected to MySQL database Successfully")
    else:
        print("Failed to connect to MySQL database")

    #us connection ka instict bna dia cursor jo bridge ka kaam krega
    cursor = connection.cursor(dictionary=True)#use dictonary because row dict ki form me milti hai
    #yield se har function me bar bar close nhi krna pdta jb me function ko call krnege ye sirf in dono line me chlega
    yield cursor
    if commit:
        connection.commit()

    cursor.close()
    connection.close()


def fetch_all_records():
    with get_db_cursor() as cursor:#yield use karne se function ruk jata hai, lekin cursor ab with block me available hai
        cursor.execute("SELECT * FROM expenses")
        expenses = cursor.fetchall()
        for expense in expenses:
            print(expense)


def fetch_expense_for_date(expense_date):
    logger.info(f"fetch_expenses_for_date called with {expense_date}")
    with get_db_cursor() as cursor:
        cursor.execute("SELECT * FROM expenses WHERE expense_date=%s",(expense_date,))
        expenses = cursor.fetchall()
        for expense in expenses:
            print(expense)
        return expenses


def insert_expense_record(expense_date,amount,category,notes):
    logger.info(f"insert_expense_record called with date: {expense_date} ,amount:{amount} ,category:{category} ,notes:{notes} ")
    with get_db_cursor(commit=True) as cursor:#commit because changes original me sath sath change ho like inplace=True
        cursor.execute("INSERT INTO expenses (expense_date,amount,category,notes) Values(%s,%s,%s,%s)",
                       (expense_date,amount,category,notes))


def delete_expense_record(expense_date):
    logger.info(f"delete_expense_record called with {expense_date}")
    with get_db_cursor(commit=True) as cursor:
        cursor.execute("DELETE FROM expenses WHERE expense_date=%s", (expense_date,))

def fetch_expense_summary(expense_date_start ,expense_date_end):
    logger.info(f"fetch_expense_summary called with start:{expense_date_start} ,end:{expense_date_end}")
    with get_db_cursor() as cursor:
        cursor.execute(
              '''select category,sum(amount) as total_amount
                        from expenses where expense_date
                        BETWEEN	 %s and %s
                        group by category''',
                       (expense_date_start,expense_date_end)
                       )
        data=cursor.fetchall()#FETCHALL:- cursor me store query ke result ko python me le aata hai
        return data
if __name__ == "__main__":
    #fetch_all_records()
    insert_expense_record("2025-09-24",20,"grocery","cold soap")
    print("************Expense for 8/01**************")
    fetch_expense_for_date("2024-08-28")
    print("************Expense for 9/24**************")
    fetch_expense_for_date("2025-09-24")
    print("************Delete for 09/24**************")
    delete_expense_record("2025-07-18")
    print("************not show  9/24**************")
    fetch_expense_for_date("2025-09-24")
    print("************show summary bewtween 8/1 to 8/5**************")
    data=fetch_expense_summary("2024-08-01" ,"2024-08-05")
    for i in data:
        print(i)



