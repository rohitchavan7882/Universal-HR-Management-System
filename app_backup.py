
import streamlit as st
import sqlite3
from pathlib import Path
from datetime import date

# -------------------------------
# APPLICATION CONFIGURATION
# -------------------------------

st.set_page_config(
    page_title="Universal HR Management System",
    page_icon="👥",
    layout="wide"
)

st.title("👥 Universal HR Management System")
st.caption("Employee Management | Multi-Industry HR Platform")

# -------------------------------
# DATABASE CONFIGURATION
# -------------------------------

Path("database").mkdir(exist_ok=True)

DB_PATH = "database/hr_database.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def create_table():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            employee_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            department TEXT NOT NULL,
            designation TEXT NOT NULL,
            employment_type TEXT NOT NULL,
            industry TEXT NOT NULL,
            location TEXT NOT NULL,
            joining_date TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

create_table()

# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("HR Navigation")

page = st.sidebar.radio(
    "Select Module",
    ["Dashboard", "Employee Management"]
)

# -------------------------------
# DASHBOARD
# -------------------------------

if page == "Dashboard":

    conn = get_connection()

    total = conn.execute(
        "SELECT COUNT(*) FROM employees"
    ).fetchone()[0]

    active = conn.execute(
        "SELECT COUNT(*) FROM employees WHERE status='Active'"
    ).fetchone()[0]

    inactive = conn.execute(
        "SELECT COUNT(*) FROM employees WHERE status='Inactive'"
    ).fetchone()[0]

    conn.close()

    st.subheader("Workforce Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Employees", total)
    col2.metric("Active Employees", active)
    col3.metric("Inactive Employees", inactive)

    st.info(
        "Welcome to your universal HR platform. "
        "Start by registering employees in Employee Management."
    )

# -------------------------------
# EMPLOYEE MANAGEMENT
# -------------------------------

elif page == "Employee Management":

    st.header("Employee Management")

    tab1, tab2 = st.tabs(
        ["Register Employee", "Employee Directory"]
    )

    # REGISTER EMPLOYEE

    with tab1:

        st.subheader("Add New Employee")

        with st.form("employee_form"):

            col1, col2 = st.columns(2)

            employee_id = col1.text_input("Employee ID")
            name = col2.text_input("Full Name")

            email = col1.text_input("Email Address")
            department = col2.selectbox(
                "Department",
                [
                    "Human Resources",
                    "Finance",
                    "IT",
                    "Production",
                    "Operations",
                    "Sales",
                    "Marketing",
                    "Administration",
                    "Quality"
                ]
            )

            designation = col1.text_input("Designation")

            employment_type = col2.selectbox(
                "Employment Type",
                [
                    "Permanent",
                    "Contract",
                    "Intern",
                    "Trainee",
                    "Consultant"
                ]
            )

            industry = col1.selectbox(
                "Industry",
                [
                    "Manufacturing",
                    "Automobile",
                    "IT",
                    "Banking",
                    "Healthcare",
                    "Retail",
                    "Other"
                ]
            )

            location = col2.text_input("Work Location")

            joining_date = st.date_input(
                "Joining Date",
                value=date.today()
            )

            status = st.selectbox(
                "Employment Status",
                ["Active", "Inactive"]
            )

            submitted = st.form_submit_button(
                "Register Employee"
            )

            if submitted:

                if not all([
                    employee_id.strip(),
                    name.strip(),
                    email.strip(),
                    designation.strip(),
                    location.strip()
                ]):
                    st.error("Please complete all required fields.")

                elif "@" not in email or "." not in email:
                    st.error("Please enter a valid email address.")

                else:

                    try:

                        conn = get_connection()

                        conn.execute("""
                            INSERT INTO employees VALUES
                            (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            employee_id.strip(),
                            name.strip(),
                            email.strip().lower(),
                            department,
                            designation.strip(),
                            employment_type,
                            industry,
                            location.strip(),
                            joining_date.isoformat(),
                            status
                        ))

                        conn.commit()
                        conn.close()

                        st.success(
                            f"Employee {name} registered successfully!"
                        )

                    except sqlite3.IntegrityError:

                        st.error(
                            "Employee ID or email already exists."
                        )

    # EMPLOYEE DIRECTORY

    with tab2:

        st.subheader("Employee Directory")

        search = st.text_input(
            "Search by Employee ID, Name or Department"
        )

        conn = get_connection()

        if search:

            employees = conn.execute("""
                SELECT * FROM employees
                WHERE employee_id LIKE ?
                OR name LIKE ?
                OR department LIKE ?
            """, (
                f"%{search}%",
                f"%{search}%",
                f"%{search}%"
            )).fetchall()

        else:

            employees = conn.execute("""
                SELECT * FROM employees
                ORDER BY joining_date DESC
            """).fetchall()

        conn.close()

        columns = [
            "Employee ID",
            "Name",
            "Email",
            "Department",
            "Designation",
            "Employment Type",
            "Industry",
            "Location",
            "Joining Date",
            "Status"
        ]

        if employees:

            st.dataframe(
                employees,
                column_config={
                    "Email": st.column_config.TextColumn(
                        "Email",
                        width="medium"
                    )
                },
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Total matching employees: {len(employees)}"
            )

        else:

            st.info("No employee records found.")
