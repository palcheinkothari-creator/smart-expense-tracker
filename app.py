
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from datetime import date
from database import (
    create_table,
    add_expense,
    get_expenses,
    delete_expense,
    create_budget_table,
    set_budget,
    get_budget
)

# Page configuration
st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Create database table
create_table()
create_budget_table()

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


# Monthly Budget Management
st.divider()
st.subheader("💰 Monthly Budget Management")

current_month = date.today().strftime("%Y-%m")

with st.expander("Set or Update Monthly Budget"):
    monthly_budget = st.number_input(
        "Enter your monthly budget (₹)",
        min_value=0.0,
        value=float(get_budget(current_month)),
        step=500.0
    )

    if st.button("Save Monthly Budget"):
        if monthly_budget > 0:
            set_budget(current_month, monthly_budget)
            st.success("Monthly budget saved!")
            st.rerun()
        else:
            st.warning("Please enter a budget greater than zero.")

budget = get_budget(current_month)

if budget > 0:
    current_month_expenses = get_expenses()

    monthly_spending = sum(
        expense[2]
        for expense in current_month_expenses
        if expense[4].startswith(current_month)
    )

    remaining = budget - monthly_spending

    col1, col2, col3 = st.columns(3)

    col1.metric("Monthly Budget", f"₹{budget:,.2f}")
    col2.metric("Spent This Month", f"₹{monthly_spending:,.2f}")
    col3.metric("Remaining Budget", f"₹{remaining:,.2f}")

    progress = min(monthly_spending / budget, 1.0)

    st.progress(progress)

    if monthly_spending > budget:
        st.error("You have exceeded your monthly budget!")
    elif monthly_spending >= budget * 0.8:
        st.warning("You have used 80% or more of your budget.")
    else:
        st.success("You are within your monthly budget!")
else:
    st.info("Set your monthly budget to start tracking your spending.")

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

# Transaction History and Filters
    st.subheader("📋 Transaction History")

    st.write("Search and filter your expenses.")

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        search_query = st.text_input(
            "🔍 Search Expense",
            placeholder="Enter expense name..."
        )

    with filter_col2:
        selected_category = st.selectbox(
            "Filter by Category",
            ["All Categories"] + sorted(df["Category"].unique().tolist())
        )

    # Apply filters
    filtered_df = df.copy()

    if search_query:
        filtered_df = filtered_df[
            filtered_df["Title"].str.contains(
                search_query,
                case=False,
                na=False
            )
        ]

    if selected_category != "All Categories":
        filtered_df = filtered_df[
            filtered_df["Category"] == selected_category
        ]

    # Display filtered transactions
    display_df = filtered_df.copy()

    display_df["Date"] = display_df["Date"].dt.strftime("%d-%m-%Y")

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(f"Showing {len(filtered_df)} of {len(df)} transactions.")

    # CSV Export
    st.subheader("📥 Export Your Expenses")

    csv_data = filtered_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Expenses as CSV",
        data=csv_data,
        file_name="my_expenses.csv",
        mime="text/csv"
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
