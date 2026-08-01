from datetime import date
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Smart Expense Tracker API")

class Expense(BaseModel):
    id: int = Field(..., gt=0)
    title: str = Field(..., min_length=1)
    amount: float = Field(..., gt=0)
    category: str = Field(..., min_length=1)
    date: date

expenses: List[Expense] = []

@app.post("/expenses", response_model=Expense, status_code=201)
def add_expense(expense: Expense):
    if any(existing.id == expense.id for existing in expenses):
        raise HTTPException(status_code=400, detail="Expense with this id already exists")
    expenses.append(expense)
    return expense

@app.get("/expenses", response_model=List[Expense])
def view_expenses(category: Optional[str] = Query(None, min_length=1)):
    if category:
        return [expense for expense in expenses if expense.category == category]
    return expenses

@app.get("/expenses/total")
def total_expenses(category: Optional[str] = Query(None, min_length=1)):
    filtered = expenses if category is None else [expense for expense in expenses if expense.category == category]
    total = sum(expense.amount for expense in filtered)
    return {"category": category, "total": total}

@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    for index, expense in enumerate(expenses):
        if expense.id == expense_id:
            expenses.pop(index)
            return
    raise HTTPException(status_code=404, detail="Expense not found")
