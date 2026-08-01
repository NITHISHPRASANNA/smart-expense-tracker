import streamlit as st
import httpx
from datetime import date
from typing import Any, Dict, List, Optional

DEFAULT_BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Smart Expense Tracker", page_icon="💰")
st.title("Smart Expense Tracker")

base_url = st.sidebar.text_input("API base URL", DEFAULT_BASE_URL)

st.sidebar.markdown("## Actions")
show_add = st.sidebar.checkbox("Show add expense form", value=True)
show_delete = st.sidebar.checkbox("Show delete expense form", value=True)

category_filter = st.text_input("Filter expenses by category", value="")

client = httpx.Client(timeout=10.0)

def fetch_expenses(category: Optional[str] = None) -> List[Dict[str, Any]]:
    params = {"category": category} if category else {}
    response = client.get(f"{base_url}/expenses", params=params)
    response.raise_for_status()
    return response.json()

def fetch_total(category: Optional[str] = None) -> Dict[str, Any]:
    params = {"category": category} if category else {}
    response = client.get(f"{base_url}/expenses/total", params=params)
    response.raise_for_status()
    return response.json()

def post_expense(expense: Dict[str, Any]) -> Dict[str, Any]:
    response = client.post(f"{base_url}/expenses", json=expense)
    response.raise_for_status()
    return response.json()

def delete_expense(expense_id: int) -> None:
    response = client.delete(f"{base_url}/expenses/{expense_id}")
    if response.status_code == 404:
        raise RuntimeError("Expense not found")
    response.raise_for_status()

with st.expander("API status and usage"): 
    st.write("Start the backend with `python -m uvicorn src.main:app --reload --host 127.0.0.1 --port 8000`.")
    st.write("Then use this UI to add, view, filter, total, and delete expenses.")

try:
    if show_add:
        st.header("Add expense")
        with st.form("add_expense_form"):
            expense_id = st.number_input("ID", min_value=1, value=1, step=1)
            title = st.text_input("Title")
            amount = st.number_input("Amount", min_value=0.01, value=1.0, step=0.5)
            category = st.text_input("Category")
            expense_date = st.date_input("Date", value=date.today())
            submitted = st.form_submit_button("Add expense")

            if submitted:
                if not title.strip() or not category.strip():
                    st.error("Title and category are required.")
                else:
                    expense_payload = {
                        "id": int(expense_id),
                        "title": title.strip(),
                        "amount": float(amount),
                        "category": category.strip(),
                        "date": expense_date.isoformat(),
                    }
                    try:
                        created = post_expense(expense_payload)
                        st.success(f"Added expense: {created['title']}")
                    except httpx.HTTPStatusError as error:
                        st.error(f"Failed to add expense: {error.response.text}")
                    except Exception as error:
                        st.error(f"Error: {error}")

    if show_delete:
        st.header("Delete expense")
        delete_id = st.number_input("Expense ID to delete", min_value=1, value=1, step=1, key="delete_id")
        if st.button("Delete expense"):
            try:
                delete_expense(int(delete_id))
                st.success(f"Deleted expense {delete_id}")
            except RuntimeError as error:
                st.error(str(error))
            except Exception as error:
                st.error(f"Error: {error}")

    st.header("Expenses")
    try:
        expenses = fetch_expenses(category_filter.strip() or None)
        st.write(f"Showing {len(expenses)} expense(s)")
        if expenses:
            st.dataframe(expenses)
        else:
            st.info("No expenses found.")

        total = fetch_total(category_filter.strip() or None)
        st.metric("Total expenses", f"{total['total']:.2f}")
        if category_filter.strip():
            st.write(f"Category: {total['category']}")
    except Exception as error:
        st.error(f"Unable to contact API at {base_url}: {error}")

except Exception as error:
    st.error(f"Unexpected error: {error}")
