from fastapi import FastAPI,HTTPException
from datetime import date
import database_helper
from typing import List
from pydantic import BaseModel

class Expense(BaseModel): #check json me jo data hai vo valid data type ka hai ki nhi
    amount: float
    category: str
    notes: str

class DateRange(BaseModel):
    expense_date_start: date
    expense_date_end: date

app=FastAPI()

@app.get("/expenses/{expense_date}",response_model=List[Expense]) #reload islye use krte hai taki agr kuch change kre hum code me tho server apne aap bnd hoke vps restart jo jata hai
#response model ki vjhe se hume vhi cheeze output me dekhne ko milegi jo basemodel me describe ki hai
def get_expenses(expense_date:date):
    expenses= database_helper.fetch_expense_for_date(expense_date)
    if expenses is None:
        raise HTTPException(status_code=404,detail="Failed to retrieve expense summary from the database.")
    return expenses


@app.post("/expenses/{expense_date}")
def add_or_update_expense(expense_date:date,expenses:List[Expense]):
    database_helper.delete_expense_record(expense_date)
    for expense in expenses:
        database_helper.insert_expense_record(expense_date,expense.amount,expense.category,expense.notes)
    return {"message":"Expense update successfully"}


@app.post("/analytics/")
def get_expense_analytics(date_range: DateRange):
    data=database_helper.fetch_expense_summary(date_range.expense_date_start,date_range.expense_date_end)
    if data is None:
        raise HTTPException(status_code=404,detail="Failed to retrieve expense summary from the database.")

    total=sum([row['total_amount'] for row in data])

    breakdown={}

    for row in data:
        percentage=row['total_amount']/total*100 if total!=0 else 0
        breakdown[row['category']]={
            "total":row['total_amount'],
            "percentage":percentage
        }

    return breakdown