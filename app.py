
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from datetime import date
from database import (
    create_table,
    add_expense,
    get_expenses,
    delete_expense
)

# Page configuration
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Create database table
create_table()

# Application heading
st.title("💰 Smart Expense Tracker")
st.write("Track your expenses, manage your budget and understand your spending.")

st.divider()

# Sidebar: Add expense
st.sidebar.header("➕ Add New Expense")

with st.sidebar.form("expense_form"):
    title = st.text_input("Expense Name")

    amount = st.number_input(
        "Amount (₹)",
        min_value=0.01,
        step=10.0
    )

    category = st.selectbox(
        "Category",
        ["Food", "Travel", "Shopping", "Education",
         "Entertainment", "Bills", "Health", "Other"]
    )

    expense_date = st.date_input(
        "Expense Date",
        value=date.today()
    )

    notes = st.text_input("Notes (Optional)")

    submitted = st.form_submit_button("Add Expense")

    if submitted:
        if title.strip():
            add_expense(
                title.strip(),
                amount,
                category,
                expense_date.isoformat(),
                notes.strip()
            )

            st.success("Expense added successfully!")
            st.rerun()
        else:
            st.error("Please enter an expense name.")

# Retrieve expenses
expenses = get_expenses()

if expenses:
    df = pd.DataFrame(
        expenses,
        columns=[
            "ID", "Title", "Amount",
            "Category", "Date", "Notes"
        ]
    )

    df["Date"] = pd.to_datetime(df["Date"])

    # Dashboard metrics
    st.subheader("📊 Expense Overview")

    total_expenses = df["Amount"].sum()
    total_transactions = len(df)
    average_expense = df["Amount"].mean()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Spending", f"₹{total_expenses:,.2f}")
    col2.metric("Total Transactions", total_transactions)
    col3.metric("Average Expense", f"₹{average_expense:,.2f}")

    st.divider()

    # Monthly spending
    st.subheader("📅 Monthly Spending")

    df["Month"] = df["Date"].dt.to_period("M").astype(str)

    monthly_data = (
        df.groupby("Month")["Amount"]
        .sum()
        .sort_index()
    )

    st.bar_chart(monthly_data)

    # Category breakdown
    st.subheader("🍕 Spending by Category")

    category_data = (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        fig, ax = plt.subplots()
        ax.pie(
            category_data,
            labels=category_data.index,
            autopct="%1.1f%%",
            startangle=90
        )
        ax.set_title("Expense Distribution")
        st.pyplot(fig)
        plt.close(fig)

    with chart_col2:
        st.write("Category-wise spending")
        st.dataframe(
            category_data.reset_index(),
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # Transaction history
    st.subheader("📋 Transaction History")

    display_df = df.copy()
    display_df["Date"] = display_df["Date"].dt.strftime("%d-%m-%Y")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # Delete transaction
    st.subheader("🗑️ Delete an Expense")

    expense_options = {
        f"#{row[0]} - {row[1]} (₹{row[2]:,.2f})": row[0]
        for row in expenses
    }

    selected_expense = st.selectbox(
        "Select transaction to delete",
        list(expense_options.keys())
    )

    if st.button("Delete Selected Expense", type="secondary"):
        delete_expense(expense_options[selected_expense])
        st.success("Expense deleted successfully!")
        st.rerun()

else:
    st.info("No expenses recorded yet. Add your first expense using the sidebar!")

    st.subheader("Your dashboard will appear here")
    st.write("Start adding expenses to see your spending insights.")

st.divider()

st.caption("Smart Expense Tracker | Built with Python, Streamlit and SQLite")
