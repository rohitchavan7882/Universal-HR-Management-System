import io
import sqlite3
from datetime import date, datetime
from pathlib import Path
import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
DATABASE_DIR = APP_DIR / "database"
EVIDENCE_DIR = APP_DIR / "compliance_evidence"
DATABASE_DIR.mkdir(exist_ok=True)
EVIDENCE_DIR.mkdir(exist_ok=True)
DB_PATH = DATABASE_DIR / "hr_database.db"

st.set_page_config(page_title="Universal HR System", layout="wide")
st.set_page_config(
    page_title="Universal HR System",
    page_icon="🏢",
    layout="wide"
)

def apply_custom_css():
     st.markdown("""
        <style>
/* Force dark text inside Active Organization Scope box */
[data-testid="stSidebar"] [data-baseweb="select"],
[data-testid="stSidebar"] [data-baseweb="select"] *,
[data-testid="stSidebar"] .stSelectbox * {
    color: #0F172A !important;
    -webkit-text-fill-color: #0F172A !important;
}

/* Keep the label "Active Organization Scope" above the box white */
[data-testid="stSidebar"] .stSelectbox > label,
[data-testid="stSidebar"] .stSelectbox > label * {
    color: #F8FAFC !important;
    -webkit-text-fill-color: #F8FAFC !important;
}

/* Dropdown menu options when clicked */
div[data-baseweb="popover"],
div[data-baseweb="popover"] * {
    color: #0F172A !important;
    -webkit-text-fill-color: #0F172A !important;
}
/* Override for Active Organization Scope select box */
[data-testid="stSidebar"] [data-baseweb="select"],
[data-testid="stSidebar"] [data-baseweb="select"] div,
[data-testid="stSidebar"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-baseweb="select"] input,
div[data-baseweb="popover"],
div[data-baseweb="popover"] * {
    color: #0F172A !important;
}
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .block-container {
            padding-top: 1.75rem;
            padding-bottom: 2.5rem;
        }

        /* 3D Layered Sidebar */
        [data-testid="stSidebar"] {
            background: linear-gradient(165deg, #0F4C81 0%, #092E4E 65%, #051B2E 100%);
            box-shadow: 6px 0 24px rgba(5, 27, 46, 0.22);
            border-right: 1px solid rgba(255, 255, 255, 0.12);
        }
        [data-testid="stSidebar"] * {
            color: #F8FAFC !important;
        }
        [data-testid="stSidebar"] [data-baseweb="select"] * {
            color: #0F172A !important;
        }

        /* 3D Hero / Module Banner */
        .hr-3d-hero {
            background: linear-gradient(135deg, #0F4C81 0%, #1665A8 55%, #1E88E5 100%);
            color: #FFFFFF;
            padding: 22px 26px;
            border-radius: 18px;
            border: 1px solid rgba(255, 255, 255, 0.22);
            box-shadow:
                0 10px 0 #092E4E,
                0 18px 28px rgba(15, 76, 129, 0.28),
                inset 0 1px 0 rgba(255, 255, 255, 0.35);
            margin-bottom: 1.25rem;
        }
        .hr-3d-hero h2 {
            margin: 0 0 6px 0;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #FFFFFF !important;
        }
        .hr-3d-hero p {
            margin: 0;
            opacity: 0.9;
            font-size: 0.95rem;
            color: #E2E8F0 !important;
        }

        /* 3D Extruded Metric Cards */
        [data-testid="stMetric"] {
            background: linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
            border: 1px solid #CBD5E1;
            border-bottom: 4px solid #0F4C81;
            border-radius: 16px;
            padding: 18px 20px;
            box-shadow:
                0 6px 0 #E2E8F0,
                0 12px 20px rgba(15, 23, 42, 0.08),
                inset 0 1px 0 #FFFFFF;
            transform: perspective(800px) translateZ(0);
            transition: transform 0.22s ease, box-shadow 0.22s ease;
        }
        [data-testid="stMetric"]:hover {
            transform: perspective(800px) translateY(-4px) rotateX(2deg);
            box-shadow:
                0 10px 0 #CBD5E1,
                0 18px 28px rgba(15, 76, 129, 0.16),
                inset 0 1px 0 #FFFFFF;
        }

        /* 3D Elevated Form & Container Cards */
        [data-testid="stForm"],
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: linear-gradient(180deg, #FFFFFF 0%, #FCFDFE 100%);
            border: 1px solid #CBD5E1;
            border-radius: 18px;
            padding: 22px;
            box-shadow:
                0 6px 0 #E2E8F0,
                0 14px 24px rgba(15, 23, 42, 0.07),
                inset 0 1px 0 #FFFFFF;
        }

        /* Recessed 3D Inputs & Select Boxes */
        .stTextInput input,
        .stNumberInput input,
        .stDateInput input,
        div[data-baseweb="select"] > div {
            background-color: #F8FAFC !important;
            border: 1px solid #CBD5E1 !important;
            border-radius: 10px !important;
            box-shadow: inset 0 2px 4px rgba(15, 23, 42, 0.06) !important;
        }
        .stTextInput input:focus,
        .stNumberInput input:focus,
        div[data-baseweb="select"] > div:focus-within {
            border-color: #0F4C81 !important;
            box-shadow:
                inset 0 2px 4px rgba(15, 23, 42, 0.04),
                0 0 0 3px rgba(15, 76, 129, 0.16) !important;
        }

        /* Tactile 3D Push Buttons */
        .stButton > button,
        .stFormSubmitButton > button {
            background: linear-gradient(180deg, #1665A8 0%, #0F4C81 100%);
            color: #FFFFFF !important;
            border: 1px solid #092E4E;
            border-radius: 10px;
            padding: 0.55rem 1.35rem;
            font-weight: 600;
            box-shadow:
                0 4px 0 #082742,
                0 8px 14px rgba(15, 76, 129, 0.25),
                inset 0 1px 0 rgba(255, 255, 255, 0.25);
            transition: transform 0.12s ease, box-shadow 0.12s ease;
        }
        .stButton > button:hover,
        .stFormSubmitButton > button:hover {
            transform: translateY(-1px);
            box-shadow:
                0 5px 0 #082742,
                0 10px 18px rgba(15, 76, 129, 0.3),
                inset 0 1px 0 rgba(255, 255, 255, 0.3);
        }
        .stButton > button:active,
        .stFormSubmitButton > button:active {
            transform: translateY(3px);
            box-shadow:
                0 1px 0 #082742,
                0 3px 6px rgba(15, 76, 129, 0.2);
        }

        /* 3D Segmented Tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            background: #E2E8F0;
            padding: 5px;
            border-radius: 12px;
            box-shadow: inset 0 2px 4px rgba(15, 23, 42, 0.08);
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: 9px;
            padding: 7px 16px;
            font-weight: 600;
        }
        .stTabs [aria-selected="true"] {
            background: #FFFFFF !important;
            color: #0F4C81 !important;
            box-shadow:
                0 3px 0 #CBD5E1,
                0 6px 10px rgba(15, 23, 42, 0.08) !important;
        }
        </style>
    """, unsafe_allow_html=True)

# Call the function here so it loads on every page/module
apply_custom_css()


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def column_exists(conn: sqlite3.Connection, table_name: str, column_name: str) -> bool:
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return any(r["name"] == column_name for r in rows)


def ensure_schema():
    """Creates all tables and adds missing columns in safe order without losing existing data."""
    with get_connection() as conn:
        # 1. Organizations master
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS organizations (
                organization_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_name TEXT NOT NULL UNIQUE,
                industry TEXT NOT NULL,
                location TEXT,
                email TEXT,
                status TEXT DEFAULT 'Active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # Add extra organization columns BEFORE inserting/updating them
        org_columns = {
            "state_jurisdiction": "TEXT DEFAULT 'Maharashtra'",
            "cin_or_reg_no": "TEXT",
            "gst_no": "TEXT",
            "phone": "TEXT",
        }
        for col_name, col_def in org_columns.items():
            if not column_exists(conn, "organizations", col_name):
                conn.execute(f"ALTER TABLE organizations ADD COLUMN {col_name} {col_def}")

        conn.execute(
            """
            INSERT OR IGNORE INTO organizations (
                organization_id, organization_name, industry, location, state_jurisdiction, status
            )
            VALUES (1, 'Legacy Organization', 'General', 'Not Specified', 'Maharashtra', 'Active')
            """
        )
        conn.execute(
            """
            UPDATE organizations
            SET state_jurisdiction = COALESCE(state_jurisdiction, 'Maharashtra')
            WHERE organization_id = 1
            """
        )

        # 2. Branches & Locations
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS organization_branches (
                branch_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER NOT NULL,
                branch_name TEXT NOT NULL,
                branch_type TEXT DEFAULT 'Office',
                address TEXT,
                city TEXT,
                state TEXT DEFAULT 'Maharashtra',
                pincode TEXT,
                headcount_capacity INTEGER DEFAULT 100,
                status TEXT DEFAULT 'Active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
            )
            """
        )

        # 3. HR Administrators
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS hr_administrators (
                admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER NOT NULL,
                branch_id INTEGER,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT,
                role_title TEXT DEFAULT 'HR Manager',
                access_level TEXT DEFAULT 'Org Admin',
                status TEXT DEFAULT 'Active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id),
                FOREIGN KEY (branch_id) REFERENCES organization_branches(branch_id)
            )
            """
        )

        # 4. Upgrade employees table safely
        if not column_exists(conn, "employees", "organization_id"):
            conn.execute(
                "ALTER TABLE employees ADD COLUMN organization_id INTEGER REFERENCES organizations(organization_id)"
            )
        if not column_exists(conn, "employees", "branch_id"):
            conn.execute(
                "ALTER TABLE employees ADD COLUMN branch_id INTEGER REFERENCES organization_branches(branch_id)"
            )
        conn.execute("UPDATE employees SET organization_id = 1 WHERE organization_id IS NULL")

        # 5. Contractors
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contractors (
                contractor_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER NOT NULL,
                branch_id INTEGER,
                contractor_name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT,
                email TEXT,
                agreement_no TEXT,
                agreement_start_date TEXT,
                agreement_end_date TEXT,
                licence_no TEXT,
                licence_expiry_date TEXT,
                max_workers_allowed INTEGER DEFAULT 50,
                status TEXT DEFAULT 'Active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id),
                FOREIGN KEY (branch_id) REFERENCES organization_branches(branch_id)
            )
            """
        )

        # 6. Contract Workers
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS contract_workers (
                contract_worker_id INTEGER PRIMARY KEY AUTOINCREMENT,
                worker_code TEXT UNIQUE,
                organization_id INTEGER NOT NULL,
                branch_id INTEGER,
                contractor_id INTEGER NOT NULL,
                full_name TEXT NOT NULL,
                skill_category TEXT DEFAULT 'Skilled',
                deployment_area TEXT,
                deployment_start_date TEXT,
                deployment_end_date TEXT,
                daily_wage REAL DEFAULT 0.0,
                monthly_wage REAL DEFAULT 0.0,
                uan_no TEXT,
                esic_no TEXT,
                status TEXT DEFAULT 'Active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id),
                FOREIGN KEY (branch_id) REFERENCES organization_branches(branch_id),
                FOREIGN KEY (contractor_id) REFERENCES contractors(contractor_id)
            )
            """
        )

        # 7. Labour Compliance Requirements & Records
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS compliance_requirements (
                requirement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER NOT NULL,
                branch_id INTEGER,
                act_or_rule_name TEXT NOT NULL,
                jurisdiction TEXT DEFAULT 'Maharashtra',
                category TEXT DEFAULT 'Statutory Filing',
                frequency TEXT DEFAULT 'Monthly',
                due_date TEXT,
                applicability_criteria TEXT,
                applicability_status TEXT DEFAULT 'Applicable',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id),
                FOREIGN KEY (branch_id) REFERENCES organization_branches(branch_id)
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS compliance_records (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                requirement_id INTEGER NOT NULL,
                organization_id INTEGER NOT NULL,
                period_label TEXT NOT NULL,
                due_date TEXT,
                filing_date TEXT,
                compliance_status TEXT DEFAULT 'Pending',
                evidence_file TEXT,
                remarks TEXT,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (requirement_id) REFERENCES compliance_requirements(requirement_id),
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
            )
            """
        )

        # Seed default Central & Maharashtra starter compliance rules for Org 1 if empty
        existing_req = conn.execute(
            "SELECT COUNT(*) FROM compliance_requirements WHERE organization_id = 1"
        ).fetchone()[0]
        if existing_req == 0:
            starter_rules = [
                (
                    1,
                    None,
                    "EPF & MP Act — Monthly ECR & Contribution Remittance",
                    "Central",
                    "Social Security",
                    "Monthly",
                    f"{date.today().strftime('%Y-%m')}-15",
                    "Applicable to establishments meeting statutory employee/worker threshold.",
                    "Applicable",
                ),
                (
                    1,
                    None,
                    "ESI Act — Monthly Contribution & Return",
                    "Central",
                    "Social Security",
                    "Monthly",
                    f"{date.today().strftime('%Y-%m')}-15",
                    "Applicable to covered establishments and eligible wage thresholds.",
                    "Applicable",
                ),
                (
                    1,
                    None,
                    "Maharashtra State Tax on Professions (PT) Return",
                    "Maharashtra",
                    "State Tax",
                    "Monthly",
                    f"{date.today().strftime('%Y-%m')}-30",
                    "Applicable to employers & enrolled persons in Maharashtra.",
                    "Applicable",
                ),
                (
                    1,
                    None,
                    "Maharashtra Shops & Establishments / CLRA Licence & Register Check",
                    "Maharashtra",
                    "Establishment & Contract Labour",
                    "Quarterly",
                    f"{date.today().year}-12-31",
                    "Verify registration, contract labour licence validity, registers, and wage records.",
                    "Applicable",
                ),
            ]
            conn.executemany(
                """
                INSERT INTO compliance_requirements (
                    organization_id, branch_id, act_or_rule_name, jurisdiction,
                    category, frequency, due_date, applicability_criteria, applicability_status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                starter_rules,
            )

        # 8. Attendance & Leave
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS attendance_logs (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER NOT NULL,
                branch_id INTEGER,
                worker_type TEXT NOT NULL CHECK (worker_type IN ('Direct Employee', 'Contract Worker')),
                worker_identifier TEXT NOT NULL,
                worker_name TEXT NOT NULL,
                attendance_date TEXT NOT NULL,
                shift_name TEXT DEFAULT 'General',
                status TEXT NOT NULL DEFAULT 'Present',
                overtime_hours REAL DEFAULT 0.0,
                remarks TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS leave_requests (
                leave_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER NOT NULL,
                worker_type TEXT NOT NULL CHECK (worker_type IN ('Direct Employee', 'Contract Worker')),
                worker_identifier TEXT NOT NULL,
                worker_name TEXT NOT NULL,
                leave_type TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                days_count REAL NOT NULL DEFAULT 1.0,
                reason TEXT,
                approval_status TEXT DEFAULT 'Pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
            )
            """
        )

        # 9. Performance & Achievements
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS performance_reviews (
                review_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER NOT NULL,
                employee_identifier TEXT NOT NULL,
                employee_name TEXT NOT NULL,
                review_period TEXT NOT NULL,
                kpi_target_ach_pct REAL DEFAULT 80.0,
                appraisal_rating REAL DEFAULT 4.0,
                reviewer_name TEXT,
                status TEXT DEFAULT 'Completed',
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
            )
            """
        )

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS employee_achievements (
                achievement_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER NOT NULL,
                employee_identifier TEXT NOT NULL,
                employee_name TEXT NOT NULL,
                title TEXT NOT NULL,
                category TEXT DEFAULT 'Excellence Award',
                award_date TEXT,
                recognized_by TEXT,
                description TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (organization_id) REFERENCES organizations(organization_id)
            )
            """
        )

        # 10. Audit / Activity Logs
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_id INTEGER,
                actor_name TEXT,
                actor_role TEXT,
                module_name TEXT NOT NULL,
                action_summary TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        conn.commit()


ensure_schema()


def log_audit(module_name: str, action_summary: str, org_id: int | None = None):
    actor_name = st.session_state.get("auth_user", "Rohit Chavan")
    actor_role = st.session_state.get("auth_role", "Org Admin")
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO audit_logs (organization_id, actor_name, actor_role, module_name, action_summary)
            VALUES (?, ?, ?, ?, ?)
            """,
            (org_id, actor_name, actor_role, module_name, action_summary),
        )
        conn.commit()


def query_df(sql: str, params: tuple = ()) -> pd.DataFrame:
    with get_connection() as conn:
        return pd.read_sql_query(sql, conn, params=params)


def get_table_columns(table_name: str) -> list[str]:
    with get_connection() as conn:
        rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
        return [r["name"] for r in rows]


def build_excel_bytes(sheets: dict[str, pd.DataFrame]) -> bytes:
    """Exports one or more DataFrames to an .xlsx workbook (falls back to CSV-compatible zip/xlsx engine)."""
    output = io.BytesIO()
    try:
        with pd.ExcelWriter(output, engine="openpyxl") as writer:
            for sheet_name, df in sheets.items():
                safe_name = sheet_name[:31]
                (df if not df.empty else pd.DataFrame({"Info": ["No records"]})).to_excel(
                    writer, sheet_name=safe_name, index=False
                )
        return output.getvalue()
    except Exception:
        # Fallback if openpyxl is not installed in the current environment
        csv_bundle = io.BytesIO()
        for sheet_name, df in sheets.items():
            csv_bundle.write(f"=== {sheet_name} ===\n".encode("utf-8"))
            csv_bundle.write(df.to_csv(index=False).encode("utf-8"))
            csv_bundle.write(b"\n")
        return csv_bundle.getvalue()


def build_pdf_or_report_bytes(title: str, subtitle: str, summary_lines: list[str], df: pd.DataFrame) -> tuple[bytes, str]:
    """Generates a real PDF if fpdf2/reportlab is available, otherwise a clean formatted report file."""
    try:
        from fpdf import FPDF  # type: ignore

        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 15)
        pdf.cell(0, 10, title, ln=True)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 7, subtitle, ln=True)
        pdf.ln(3)
        for line in summary_lines:
            pdf.cell(0, 6, line, ln=True)
        pdf.ln(4)
        pdf.set_font("Helvetica", "", 8)
        if not df.empty:
            text_table = df.head(35).to_string(index=False)
            for row_line in text_table.splitlines():
                pdf.cell(0, 5, row_line[:115], ln=True)
        raw = pdf.output(dest="S")
        pdf_bytes = raw.encode("latin-1") if isinstance(raw, str) else bytes(raw)
        return pdf_bytes, "application/pdf"
    except Exception:
        lines = [
            title,
            subtitle,
            "=" * 60,
            *summary_lines,
            "-" * 60,
            df.to_string(index=False) if not df.empty else "No records available.",
        ]
        return "\n".join(lines).encode("utf-8"), "text/plain"


# --- AUTHENTICATION & ROLE CONTEXT ---
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = True
if "auth_user" not in st.session_state:
    st.session_state["auth_user"] = "Rohit Chavan (HR Lead)"
if "auth_role" not in st.session_state:
    st.session_state["auth_role"] = "Super Admin"
if "locked_org_id" not in st.session_state:
    st.session_state["locked_org_id"] = None

# --- SIDEBAR ---
st.sidebar.title("Universal HR System")
st.sidebar.caption(f"User: **{st.session_state['auth_user']}** ({st.session_state['auth_role']})")

orgs_df = query_df("SELECT * FROM organizations ORDER BY organization_id ASC")
org_options = {"All Organizations": None}
for _, row in orgs_df.iterrows():
    org_options[f"{row['organization_name']} (ID: {row['organization_id']})"] = int(row["organization_id"])

if st.session_state["locked_org_id"] is not None:
    matching_labels = [k for k, v in org_options.items() if v == st.session_state["locked_org_id"]]
    selected_org_label = matching_labels[0] if matching_labels else list(org_options.keys())[0]
    st.sidebar.selectbox("Active Organization Scope (Locked)", options=[selected_org_label], disabled=True)
    active_org_id = st.session_state["locked_org_id"]
else:
    default_idx = 1 if len(org_options) > 1 else 0
    selected_org_label = st.sidebar.selectbox(
        "Active Organization Scope",
        options=list(org_options.keys()),
        index=default_idx,
    )
    active_org_id = org_options[selected_org_label]

page = st.sidebar.radio(
    "Modules",
    [
        "1. Organization Management",
        "2. Contractor Management",
        "3. Contract Worker Management",
        "4. Labour Compliance Dashboard",
        "5. Attendance and Leave",
        "6. Performance and Achievements",
        "7. HR Analytics and Reports",
        "8. Authentication and Deployment",
    ],
)

org_map = {
    f"{r['organization_name']} (ID: {r['organization_id']})": int(r["organization_id"])
    for _, r in orgs_df.iterrows()
}


def branches_for_org(org_id: int | None) -> pd.DataFrame:
    if org_id:
        return query_df(
            """
            SELECT b.*, o.organization_name
            FROM organization_branches b
            JOIN organizations o ON b.organization_id = o.organization_id
            WHERE b.organization_id = ?
            ORDER BY b.branch_id DESC
            """,
            (org_id,),
        )
    return query_df(
        """
        SELECT b.*, o.organization_name
        FROM organization_branches b
        JOIN organizations o ON b.organization_id = o.organization_id
        ORDER BY b.branch_id DESC
        """
    )


# ==============================================================================
# 1. ORGANIZATION MANAGEMENT
# ==============================================================================
if page == "1. Organization Management":
    st.title("1. Organization Management")
    st.caption("Register multiple companies, branches/locations, and HR administrators.")

    branches_df = branches_for_org(active_org_id)
    admins_df = (
        query_df(
            """
            SELECT a.admin_id, o.organization_name, b.branch_name, a.full_name,
                   a.email, a.phone, a.role_title, a.access_level, a.status, a.created_at
            FROM hr_administrators a
            JOIN organizations o ON a.organization_id = o.organization_id
            LEFT JOIN organization_branches b ON a.branch_id = b.branch_id
            WHERE a.organization_id = ?
            ORDER BY a.admin_id DESC
            """,
            (active_org_id,),
        )
        if active_org_id
        else query_df(
            """
            SELECT a.admin_id, o.organization_name, b.branch_name, a.full_name,
                   a.email, a.phone, a.role_title, a.access_level, a.status, a.created_at
            FROM hr_administrators a
            JOIN organizations o ON a.organization_id = o.organization_id
            LEFT JOIN organization_branches b ON a.branch_id = b.branch_id
            ORDER BY a.admin_id DESC
            """
        )
    )

    m1, m2, m3 = st.columns(3)
    m1.metric("Companies / Organizations", len(orgs_df))
    m2.metric("Branches & Locations", len(branches_df))
    m3.metric("HR Administrators", len(admins_df))

    tab1, tab2, tab3 = st.tabs(["Companies", "Branches & Locations", "HR Administrators"])

    with tab1:
        st.subheader("Register Company / Organization")
        with st.form("org_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            org_name = c1.text_input("Organization Name *")
            industry = c2.text_input("Industry *", placeholder="e.g., Automotive, Manufacturing, IT")
            c3, c4 = st.columns(2)
            location = c3.text_input("Headquarters / City", placeholder="e.g., Pimpri-Chinchwad / Pune")
            state_jur = c4.text_input("State Jurisdiction", value="Maharashtra")
            c5, c6 = st.columns(2)
            cin_no = c5.text_input("CIN / Registration No.")
            gst_no = c6.text_input("GST No.")
            c7, c8, c9 = st.columns(3)
            email = c7.text_input("Official Email")
            phone = c8.text_input("Phone")
            status = c9.selectbox("Status", ["Active", "Inactive"])

            if st.form_submit_button("Save Organization"):
                if not org_name.strip() or not industry.strip():
                    st.error("Organization Name and Industry are required.")
                else:
                    try:
                        with get_connection() as conn:
                            cur = conn.execute(
                                """
                                INSERT INTO organizations (
                                    organization_name, industry, location, state_jurisdiction,
                                    cin_or_reg_no, gst_no, email, phone, status
                                )
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    org_name.strip(),
                                    industry.strip(),
                                    location.strip() or None,
                                    state_jur.strip() or "Maharashtra",
                                    cin_no.strip() or None,
                                    gst_no.strip() or None,
                                    email.strip() or None,
                                    phone.strip() or None,
                                    status,
                                ),
                            )
                            conn.commit()
                            log_audit("Organization Management", f"Added organization '{org_name.strip()}'", cur.lastrowid)
                        st.success("Organization saved.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("An organization with that name already exists.")

        st.subheader("Registered Organizations")
        st.dataframe(orgs_df, use_container_width=True, hide_index=True)

    with tab2:
        st.subheader("Add Branch / Plant / Location")
        with st.form("branch_form", clear_on_submit=True):
            b1, b2, b3 = st.columns(3)
            chosen_org = b1.selectbox("Organization *", list(org_map.keys()))
            branch_name = b2.text_input("Branch / Plant Name *", placeholder="e.g., Chakan Plant")
            branch_type = b3.selectbox(
                "Type", ["Head Office", "Manufacturing Plant", "Regional Office", "Warehouse", "Branch"]
            )
            b4, b5, b6 = st.columns(3)
            city = b4.text_input("City", placeholder="e.g., Pune")
            state = b5.text_input("State", value="Maharashtra")
            pincode = b6.text_input("Pincode")
            b7, b8 = st.columns([2, 1])
            address = b7.text_input("Address")
            capacity = b8.number_input("Headcount Capacity", min_value=1, value=150, step=10)

            if st.form_submit_button("Save Branch"):
                if not branch_name.strip():
                    st.error("Branch Name is required.")
                else:
                    target_org_id = org_map[chosen_org]
                    with get_connection() as conn:
                        conn.execute(
                            """
                            INSERT INTO organization_branches (
                                organization_id, branch_name, branch_type, address,
                                city, state, pincode, headcount_capacity, status
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Active')
                            """,
                            (
                                target_org_id,
                                branch_name.strip(),
                                branch_type,
                                address.strip() or None,
                                city.strip() or None,
                                state.strip() or "Maharashtra",
                                pincode.strip() or None,
                                int(capacity),
                            ),
                        )
                        conn.commit()
                    log_audit("Organization Management", f"Added branch '{branch_name.strip()}'", target_org_id)
                    st.success("Branch saved.")
                    st.rerun()

        st.subheader("Branches & Locations")
        if not branches_df.empty:
            st.dataframe(branches_df, use_container_width=True, hide_index=True)
        else:
            st.info("No branches found for this scope yet.")

    with tab3:
        st.subheader("Register HR Administrator")
        sel_admin_org = st.selectbox("Organization *", list(org_map.keys()), key="org_admin_picker")
        admin_org_id = org_map[sel_admin_org]
        org_br_df = branches_for_org(admin_org_id)
        br_map = {"Organization-Wide": None}
        for _, br in org_br_df.iterrows():
            br_map[f"{br['branch_name']} (ID: {br['branch_id']})"] = int(br["branch_id"])

        with st.form("admin_form", clear_on_submit=True):
            a1, a2, a3 = st.columns(3)
            full_name = a1.text_input("Full Name *")
            email = a2.text_input("Email *")
            phone = a3.text_input("Phone")
            a4, a5, a6 = st.columns(3)
            chosen_br = a4.selectbox("Branch Scope", list(br_map.keys()))
            role_title = a5.text_input("Role Title", value="HR Manager")
            access_level = a6.selectbox(
                "Permission Level", ["Super Admin", "Org Admin", "Branch HR", "Compliance Lead", "Viewer"]
            )

            if st.form_submit_button("Save HR Administrator"):
                if not full_name.strip() or not email.strip():
                    st.error("Full Name and Email are required.")
                else:
                    try:
                        with get_connection() as conn:
                            conn.execute(
                                """
                                INSERT INTO hr_administrators (
                                    organization_id, branch_id, full_name, email,
                                    phone, role_title, access_level, status
                                )
                                VALUES (?, ?, ?, ?, ?, ?, ?, 'Active')
                                """,
                                (
                                    admin_org_id,
                                    br_map[chosen_br],
                                    full_name.strip(),
                                    email.strip(),
                                    phone.strip() or None,
                                    role_title.strip() or "HR Manager",
                                    access_level,
                                ),
                            )
                            conn.commit()
                        log_audit("Organization Management", f"Registered HR Admin '{full_name.strip()}'", admin_org_id)
                        st.success("HR Administrator saved.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("An administrator with that email already exists.")

        st.subheader("HR Administrators")
        if not admins_df.empty:
            st.dataframe(admins_df, use_container_width=True, hide_index=True)
        else:
            st.info("No HR administrators found for this scope yet.")


# ==============================================================================
# 2. CONTRACTOR MANAGEMENT
# ==============================================================================
elif page == "2. Contractor Management":
    st.title("2. Contractor Management")
    st.caption("Register contractors, agreements, licences, and contract periods.")

    contractors_df = (
        query_df(
            """
            SELECT c.*, o.organization_name, b.branch_name
            FROM contractors c
            JOIN organizations o ON c.organization_id = o.organization_id
            LEFT JOIN organization_branches b ON c.branch_id = b.branch_id
            WHERE c.organization_id = ?
            ORDER BY c.contractor_id DESC
            """,
            (active_org_id,),
        )
        if active_org_id
        else query_df(
            """
            SELECT c.*, o.organization_name, b.branch_name
            FROM contractors c
            JOIN organizations o ON c.organization_id = o.organization_id
            LEFT JOIN organization_branches b ON c.branch_id = b.branch_id
            ORDER BY c.contractor_id DESC
            """
        )
    )

    today_str = date.today().isoformat()
    expiring_count = 0
    if not contractors_df.empty and "licence_expiry_date" in contractors_df.columns:
        valid_exp = contractors_df["licence_expiry_date"].dropna()
        expiring_count = int((valid_exp <= today_str).sum())

    k1, k2, k3 = st.columns(3)
    k1.metric("Registered Contractors", len(contractors_df))
    k2.metric(
        "Max Contract Headcount Cap",
        int(contractors_df["max_workers_allowed"].fillna(0).sum()) if not contractors_df.empty else 0,
    )
    k3.metric("Expired / Due Licences", expiring_count)

    with st.form("contractor_form", clear_on_submit=True):
        c1, c2, c3 = st.columns(3)
        chosen_org = c1.selectbox("Organization *", list(org_map.keys()))
        c_org_id = org_map[chosen_org]
        c_br_df = branches_for_org(c_org_id)
        c_br_map = {"General / Any Branch": None}
        for _, br in c_br_df.iterrows():
            c_br_map[f"{br['branch_name']} (ID: {br['branch_id']})"] = int(br["branch_id"])

        chosen_br = c2.selectbox("Branch", list(c_br_map.keys()))
        contractor_name = c3.text_input("Contractor / Vendor Name *")

        c4, c5, c6 = st.columns(3)
        contact_person = c4.text_input("Contact Person")
        phone = c5.text_input("Phone")
        email = c6.text_input("Email")

        c7, c8, c9 = st.columns(3)
        agreement_no = c7.text_input("Agreement No.")
        agg_start = c8.date_input("Contract Start Date", value=date.today())
        agg_end = c9.date_input("Contract End Date", value=date(date.today().year, 12, 31))

        c10, c11, c12 = st.columns(3)
        licence_no = c10.text_input("Labour Licence No.")
        lic_expiry = c11.date_input("Licence Expiry Date", value=date(date.today().year, 12, 31))
        max_workers = c12.number_input("Max Workers Allowed", min_value=1, value=25, step=5)

        if st.form_submit_button("Save Contractor"):
            if not contractor_name.strip():
                st.error("Contractor Name is required.")
            elif agg_end < agg_start:
                st.error("Contract End Date cannot be earlier than Contract Start Date.")
            else:
                with get_connection() as conn:
                    conn.execute(
                        """
                        INSERT INTO contractors (
                            organization_id, branch_id, contractor_name, contact_person,
                            phone, email, agreement_no, agreement_start_date, agreement_end_date,
                            licence_no, licence_expiry_date, max_workers_allowed, status
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Active')
                        """,
                        (
                            c_org_id,
                            c_br_map[chosen_br],
                            contractor_name.strip(),
                            contact_person.strip() or None,
                            phone.strip() or None,
                            email.strip() or None,
                            agreement_no.strip() or None,
                            agg_start.isoformat(),
                            agg_end.isoformat(),
                            licence_no.strip() or None,
                            lic_expiry.isoformat(),
                            int(max_workers),
                        ),
                    )
                    conn.commit()
                log_audit("Contractor Management", f"Registered contractor '{contractor_name.strip()}'", c_org_id)
                st.success("Contractor saved.")
                st.rerun()

    st.subheader("Contractors & Licences Register")
    if not contractors_df.empty:
        st.dataframe(contractors_df, use_container_width=True, hide_index=True)
    else:
        st.info("No contractors registered yet.")


# ==============================================================================
# 3. CONTRACT WORKER MANAGEMENT
# ==============================================================================
elif page == "3. Contract Worker Management":
    st.title("3. Contract Worker Management")
    st.caption("Worker registration, contractor mapping, deployment, and wage records.")

    workers_df = (
        query_df(
            """
            SELECT w.*, c.contractor_name, o.organization_name, b.branch_name
            FROM contract_workers w
            JOIN contractors c ON w.contractor_id = c.contractor_id
            JOIN organizations o ON w.organization_id = o.organization_id
            LEFT JOIN organization_branches b ON w.branch_id = b.branch_id
            WHERE w.organization_id = ?
            ORDER BY w.contract_worker_id DESC
            """,
            (active_org_id,),
        )
        if active_org_id
        else query_df(
            """
            SELECT w.*, c.contractor_name, o.organization_name, b.branch_name
            FROM contract_workers w
            JOIN contractors c ON w.contractor_id = c.contractor_id
            JOIN organizations o ON w.organization_id = o.organization_id
            LEFT JOIN organization_branches b ON w.branch_id = b.branch_id
            ORDER BY w.contract_worker_id DESC
            """
        )
    )

    all_contractors = query_df(
        "SELECT contractor_id, contractor_name, organization_id FROM contractors WHERE status = 'Active'"
        + (" WHERE organization_id = ?" if False else "")
    )
    if active_org_id:
        all_contractors = query_df(
            "SELECT contractor_id, contractor_name, organization_id FROM contractors WHERE organization_id = ?",
            (active_org_id,),
        )

    w1, w2, w3 = st.columns(3)
    w1.metric("Contract Workers", len(workers_df))
    w2.metric(
        "Total Monthly Wage Outflow",
        f"₹{workers_df['monthly_wage'].fillna(0).sum():,.2f}" if not workers_df.empty else "₹0.00",
    )
    w3.metric(
        "Avg Daily Wage",
        f"₹{workers_df['daily_wage'].fillna(0).mean():,.2f}" if not workers_df.empty else "₹0.00",
    )

    if all_contractors.empty:
        st.warning("Please register at least one Contractor in **2. Contractor Management** before adding contract workers.")
    else:
        contractor_map = {
            f"{r['contractor_name']} (ID: {r['contractor_id']})": int(r["contractor_id"])
            for _, r in all_contractors.iterrows()
        }
        with st.form("contract_worker_form", clear_on_submit=True):
            f1, f2, f3 = st.columns(3)
            worker_code = f1.text_input("Worker Code *", placeholder="e.g., CW-001")
            full_name = f2.text_input("Worker Full Name *")
            chosen_contractor = f3.selectbox("Mapped Contractor *", list(contractor_map.keys()))

            mapped_cid = contractor_map[chosen_contractor]
            c_row = query_df(
                "SELECT organization_id, branch_id FROM contractors WHERE contractor_id = ?",
                (mapped_cid,),
            ).iloc[0]
            w_org_id = int(c_row["organization_id"])
            w_br_id = int(c_row["branch_id"]) if pd.notna(c_row["branch_id"]) else None

            f4, f5, f6 = st.columns(3)
            skill_cat = f4.selectbox("Skill Category", ["Unskilled", "Semi-Skilled", "Skilled", "Highly Skilled"])
            deploy_area = f5.text_input("Deployment Shop / Area", placeholder="e.g., Assembly / Dispatch")
            status = f6.selectbox("Status", ["Active", "On Leave", "Released"])

            f7, f8, f9, f10 = st.columns(4)
            dep_start = f7.date_input("Deployment Start", value=date.today())
            dep_end = f8.date_input("Deployment End", value=date(date.today().year, 12, 31))
            daily_wage = f9.number_input("Daily Wage (₹)", min_value=0.0, value=650.0, step=25.0)
            monthly_wage = f10.number_input("Monthly Wage (₹)", min_value=0.0, value=16900.0, step=500.0)

            f11, f12 = st.columns(2)
            uan_no = f11.text_input("UAN No.")
            esic_no = f12.text_input("ESIC No.")

            if st.form_submit_button("Save Contract Worker"):
                if not worker_code.strip() or not full_name.strip():
                    st.error("Worker Code and Full Name are required.")
                else:
                    try:
                        with get_connection() as conn:
                            conn.execute(
                                """
                                INSERT INTO contract_workers (
                                    worker_code, organization_id, branch_id, contractor_id,
                                    full_name, skill_category, deployment_area,
                                    deployment_start_date, deployment_end_date,
                                    daily_wage, monthly_wage, uan_no, esic_no, status
                                )
                                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                                """,
                                (
                                    worker_code.strip(),
                                    w_org_id,
                                    w_br_id,
                                    mapped_cid,
                                    full_name.strip(),
                                    skill_cat,
                                    deploy_area.strip() or None,
                                    dep_start.isoformat(),
                                    dep_end.isoformat(),
                                    float(daily_wage),
                                    float(monthly_wage),
                                    uan_no.strip() or None,
                                    esic_no.strip() or None,
                                    status,
                                ),
                            )
                            conn.commit()
                        log_audit(
                            "Contract Worker Management",
                            f"Registered contract worker '{full_name.strip()}' ({worker_code.strip()})",
                            w_org_id,
                        )
                        st.success("Contract worker saved.")
                        st.rerun()
                    except sqlite3.IntegrityError:
                        st.error("A contract worker with that Worker Code already exists.")

    st.subheader("Contract Workers & Wage Register")
    if not workers_df.empty:
        st.dataframe(workers_df, use_container_width=True, hide_index=True)
    else:
        st.info("No contract workers registered yet.")


# ==============================================================================
# 4. LABOUR COMPLIANCE DASHBOARD
# ==============================================================================
elif page == "4. Labour Compliance Dashboard":
    st.title("4. Labour Compliance Dashboard")
    st.caption(
        "Configurable Central & Maharashtra compliance items, applicability checks, due dates, evidence uploads, and alerts."
    )
    st.info(
        "Compliance Note: This module assists HR teams with tracking applicability and documentary evidence. "
        "Verify legal applicability and statutory calculations against current official Central and Maharashtra rules before production use."
    )

    reqs_df = (
        query_df(
            """
            SELECT r.*, o.organization_name
            FROM compliance_requirements r
            JOIN organizations o ON r.organization_id = o.organization_id
            WHERE r.organization_id = ?
            ORDER BY r.due_date ASC
            """,
            (active_org_id,),
        )
        if active_org_id
        else query_df(
            """
            SELECT r.*, o.organization_name
            FROM compliance_requirements r
            JOIN organizations o ON r.organization_id = o.organization_id
            ORDER BY r.due_date ASC
            """
        )
    )

    recs_df = (
        query_df(
            """
            SELECT cr.*, r.act_or_rule_name, r.jurisdiction, o.organization_name
            FROM compliance_records cr
            JOIN compliance_requirements r ON cr.requirement_id = r.requirement_id
            JOIN organizations o ON cr.organization_id = o.organization_id
            WHERE cr.organization_id = ?
            ORDER BY cr.record_id DESC
            """,
            (active_org_id,),
        )
        if active_org_id
        else query_df(
            """
            SELECT cr.*, r.act_or_rule_name, r.jurisdiction, o.organization_name
            FROM compliance_records cr
            JOIN compliance_requirements r ON cr.requirement_id = r.requirement_id
            JOIN organizations o ON cr.organization_id = o.organization_id
            ORDER BY cr.record_id DESC
            """
        )
    )

    today_str = date.today().isoformat()
    overdue_reqs = (
        int(((reqs_df["applicability_status"] == "Applicable") & (reqs_df["due_date"] < today_str)).sum())
        if not reqs_df.empty
        else 0
    )
    pending_filings = (
        int((recs_df["compliance_status"] != "Completed").sum()) if not recs_df.empty else len(reqs_df)
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Configured Compliance Rules", len(reqs_df))
    c2.metric("Overdue / Due Alerts", overdue_reqs)
    c3.metric("Pending Statutory Filings", pending_filings)

    if overdue_reqs > 0:
        st.warning(f"Alert: {overdue_reqs} applicable compliance item(s) have a due date earlier than {today_str}.")

    tab_cfg, tab_filings = st.tabs(["Applicability & Rules", "Statutory Filings & Evidence Upload"])

    with tab_cfg:
        with st.form("rule_form", clear_on_submit=True):
            r1, r2, r3 = st.columns(3)
            chosen_org = r1.selectbox("Organization *", list(org_map.keys()))
            act_name = r2.text_input("Act / Rule / Return Name *", placeholder="e.g., Maharashtra Labour Welfare Fund")
            jurisdiction = r3.selectbox("Jurisdiction", ["Maharashtra", "Central", "Multi-State"])

            r4, r5, r6, r7 = st.columns(4)
            category = r4.text_input("Category", value="Statutory Compliance")
            frequency = r5.selectbox("Frequency", ["Monthly", "Quarterly", "Half-Yearly", "Annual", "Event-Based"])
            due_dt = r6.date_input("Next Due Date", value=date.today())
            app_status = r7.selectbox("Applicability Check", ["Applicable", "Under Review", "Not Applicable"])

            app_notes = st.text_input(
                "Applicability & Headcount / Wage Notes",
                placeholder="e.g., Check threshold criteria and branch registration before filing",
            )

            if st.form_submit_button("Add Compliance Requirement"):
                if not act_name.strip():
                    st.error("Act / Rule / Return Name is required.")
                else:
                    r_org_id = org_map[chosen_org]
                    with get_connection() as conn:
                        conn.execute(
                            """
                            INSERT INTO compliance_requirements (
                                organization_id, act_or_rule_name, jurisdiction, category,
                                frequency, due_date, applicability_criteria, applicability_status
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                r_org_id,
                                act_name.strip(),
                                jurisdiction,
                                category.strip() or "Statutory Compliance",
                                frequency,
                                due_dt.isoformat(),
                                app_notes.strip() or None,
                                app_status,
                            ),
                        )
                        conn.commit()
                    log_audit("Labour Compliance", f"Added compliance rule '{act_name.strip()}'", r_org_id)
                    st.success("Compliance rule saved.")
                    st.rerun()

        st.subheader("Compliance Rules & Applicability")
        if not reqs_df.empty:
            st.dataframe(reqs_df, use_container_width=True, hide_index=True)
        else:
            st.info("No compliance rules configured.")

    with tab_filings:
        if reqs_df.empty:
            st.info("Add a compliance rule first.")
        else:
            req_map = {
                f"[{r['jurisdiction']}] {r['act_or_rule_name']} (ID: {r['requirement_id']})": (
                    int(r["requirement_id"]),
                    int(r["organization_id"]),
                )
                for _, r in reqs_df.iterrows()
            }
            with st.form("filing_form", clear_on_submit=True):
                f1, f2, f3 = st.columns(3)
                chosen_req = f1.selectbox("Compliance Requirement *", list(req_map.keys()))
                period_label = f2.text_input("Period *", value=date.today().strftime("%B %Y"))
                filing_status = f3.selectbox("Status", ["Pending", "In Progress", "Completed", "Overdue"])

                f4, f5 = st.columns(2)
                due_val = f4.date_input("Due Date", value=date.today())
                filed_val = f5.date_input("Filing Date", value=date.today())

                evidence_upload = st.file_uploader(
                    "Upload Documentary Evidence (PDF, PNG, JPG, XLSX, CSV)",
                    type=["pdf", "png", "jpg", "jpeg", "xlsx", "csv", "txt"],
                )
                remarks = st.text_input("Challan / Filing Remarks")

                if st.form_submit_button("Save Statutory Record"):
                    req_id, f_org_id = req_map[chosen_req]
                    saved_file_name = None
                    if evidence_upload is not None:
                        safe_name = f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{evidence_upload.name}"
                        dest_path = EVIDENCE_DIR / safe_name
                        dest_path.write_bytes(evidence_upload.getbuffer())
                        saved_file_name = safe_name

                    with get_connection() as conn:
                        conn.execute(
                            """
                            INSERT INTO compliance_records (
                                requirement_id, organization_id, period_label, due_date,
                                filing_date, compliance_status, evidence_file, remarks
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                req_id,
                                f_org_id,
                                period_label.strip() or date.today().strftime("%B %Y"),
                                due_val.isoformat(),
                                filed_val.isoformat() if filing_status == "Completed" else None,
                                filing_status,
                                saved_file_name,
                                remarks.strip() or None,
                            ),
                        )
                        conn.commit()
                    log_audit("Labour Compliance", f"Logged filing for '{period_label.strip()}' ({filing_status})", f_org_id)
                    st.success("Statutory record saved.")
                    st.rerun()

        st.subheader("Statutory Filings & Evidence Log")
        if not recs_df.empty:
            st.dataframe(recs_df, use_container_width=True, hide_index=True)
        else:
            st.info("No statutory filing records logged yet.")


# ==============================================================================
# 5. ATTENDANCE AND LEAVE
# ==============================================================================
elif page == "5. Attendance and Leave":
    st.title("5. Attendance and Leave")
    st.caption("Track attendance and leave requests for both direct employees and contract workers.")

    att_df = (
        query_df(
            """
            SELECT a.*, o.organization_name
            FROM attendance_logs a
            JOIN organizations o ON a.organization_id = o.organization_id
            WHERE a.organization_id = ?
            ORDER BY a.attendance_date DESC, a.attendance_id DESC
            """,
            (active_org_id,),
        )
        if active_org_id
        else query_df(
            """
            SELECT a.*, o.organization_name
            FROM attendance_logs a
            JOIN organizations o ON a.organization_id = o.organization_id
            ORDER BY a.attendance_date DESC, a.attendance_id DESC
            """
        )
    )

    leaves_df = (
        query_df(
            """
            SELECT l.*, o.organization_name
            FROM leave_requests l
            JOIN organizations o ON l.organization_id = o.organization_id
            WHERE l.organization_id = ?
            ORDER BY l.leave_id DESC
            """,
            (active_org_id,),
        )
        if active_org_id
        else query_df(
            """
            SELECT l.*, o.organization_name
            FROM leave_requests l
            JOIN organizations o ON l.organization_id = o.organization_id
            ORDER BY l.leave_id DESC
            """
        )
    )

    emp_list_df = query_df("SELECT * FROM employees" + (" WHERE organization_id = ?" if active_org_id else ""), (active_org_id,) if active_org_id else ())
    cw_list_df = query_df("SELECT worker_code, full_name, organization_id FROM contract_workers" + (" WHERE organization_id = ?" if active_org_id else ""), (active_org_id,) if active_org_id else ())

    person_choices: dict[str, tuple[str, str, str, int]] = {}
    for _, er in emp_list_df.iterrows():
        eid = str(er.get("employee_id") or er.get("id") or "EMP")
        ename = str(er.get("name") or er.get("full_name") or eid)
        eorg = int(er["organization_id"]) if pd.notna(er.get("organization_id")) else 1
        person_choices[f"[Employee] {eid} — {ename}"] = ("Direct Employee", eid, ename, eorg)
    for _, wr in cw_list_df.iterrows():
        wcode = str(wr["worker_code"] or "CW")
        wname = str(wr["full_name"])
        worg = int(wr["organization_id"])
        person_choices[f"[Contract Worker] {wcode} — {wname}"] = ("Contract Worker", wcode, wname, worg)

    tab_att, tab_lv = st.tabs(["Attendance Log", "Leave Requests & Approvals"])

    with tab_att:
        with st.form("att_form", clear_on_submit=True):
            a1, a2, a3, a4 = st.columns(4)
            if person_choices:
                sel_person = a1.selectbox("Person *", list(person_choices.keys()))
                w_type, w_id, w_name, w_org = person_choices[sel_person]
            else:
                w_type = a1.selectbox("Worker Type", ["Direct Employee", "Contract Worker"])
                w_id = st.text_input("ID / Code", value="EMP001")
                w_name = st.text_input("Name", value="Priya Sharma")
                w_org = active_org_id or 1

            att_date = a2.date_input("Date", value=date.today())
            shift_name = a3.selectbox("Shift", ["General", "Shift A", "Shift B", "Shift C"])
            att_status = a4.selectbox("Status", ["Present", "Absent", "Half-Day", "Leave", "Holiday"])

            a5, a6 = st.columns(2)
            ot_hrs = a5.number_input("Overtime Hours", min_value=0.0, value=0.0, step=0.5)
            att_remarks = a6.text_input("Remarks")

            if st.form_submit_button("Record Attendance"):
                with get_connection() as conn:
                    conn.execute(
                        """
                        INSERT INTO attendance_logs (
                            organization_id, worker_type, worker_identifier, worker_name,
                            attendance_date, shift_name, status, overtime_hours, remarks
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            w_org,
                            w_type,
                            w_id,
                            w_name,
                            att_date.isoformat(),
                            shift_name,
                            att_status,
                            float(ot_hrs),
                            att_remarks.strip() or None,
                        ),
                    )
                    conn.commit()
                log_audit("Attendance and Leave", f"Recorded {att_status} for {w_name} ({att_date.isoformat()})", w_org)
                st.success("Attendance saved.")
                st.rerun()

        st.subheader("Attendance Records")
        if not att_df.empty:
            st.dataframe(att_df, use_container_width=True, hide_index=True)
        else:
            st.info("No attendance logs yet.")

    with tab_lv:
        with st.form("leave_form", clear_on_submit=True):
            l1, l2, l3, l4 = st.columns(4)
            if person_choices:
                sel_l_person = l1.selectbox("Person *", list(person_choices.keys()), key="leave_person_sel")
                lw_type, lw_id, lw_name, lw_org = person_choices[sel_l_person]
            else:
                lw_type = l1.selectbox("Worker Type", ["Direct Employee", "Contract Worker"], key="lw_type")
                lw_id = "EMP001"
                lw_name = "Priya Sharma"
                lw_org = active_org_id or 1

            leave_type = l2.selectbox("Leave Type", ["Casual Leave", "Sick Leave", "Earned / Privilege Leave", "Unpaid Leave"])
            l_start = l3.date_input("Start Date", value=date.today())
            l_end = l4.date_input("End Date", value=date.today())

            l5, l6 = st.columns(2)
            days_cnt = l5.number_input("Days", min_value=0.5, value=1.0, step=0.5)
            l_reason = l6.text_input("Reason")

            if st.form_submit_button("Submit Leave Request"):
                with get_connection() as conn:
                    conn.execute(
                        """
                        INSERT INTO leave_requests (
                            organization_id, worker_type, worker_identifier, worker_name,
                            leave_type, start_date, end_date, days_count, reason, approval_status
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending')
                        """,
                        (
                            lw_org,
                            lw_type,
                            lw_id,
                            lw_name,
                            leave_type,
                            l_start.isoformat(),
                            l_end.isoformat(),
                            float(days_cnt),
                            l_reason.strip() or None,
                        ),
                    )
                    conn.commit()
                log_audit("Attendance and Leave", f"Submitted {leave_type} for {lw_name}", lw_org)
                st.success("Leave request submitted.")
                st.rerun()

        st.subheader("Leave Requests")
        if not leaves_df.empty:
            st.dataframe(leaves_df, use_container_width=True, hide_index=True)

            pending_leaves = leaves_df[leaves_df["approval_status"] == "Pending"]
            if not pending_leaves.empty:
                st.markdown("**Approve or Reject Pending Leave**")
                lv_map = {
                    f"Leave #{int(r['leave_id'])} — {r['worker_name']} ({r['leave_type']}, {r['days_count']}d)": int(r["leave_id"])
                    for _, r in pending_leaves.iterrows()
                }
                c_sel, c_act = st.columns([2, 1])
                chosen_lv = c_sel.selectbox("Select Pending Request", list(lv_map.keys()))
                new_lv_status = c_act.selectbox("Decision", ["Approved", "Rejected"])
                if st.button("Update Leave Status"):
                    lid = lv_map[chosen_lv]
                    with get_connection() as conn:
                        conn.execute(
                            "UPDATE leave_requests SET approval_status = ? WHERE leave_id = ?",
                            (new_lv_status, lid),
                        )
                        conn.commit()
                    log_audit("Attendance and Leave", f"Marked leave #{lid} as {new_lv_status}", active_org_id)
                    st.rerun()
        else:
            st.info("No leave requests found.")


# ==============================================================================
# 6. PERFORMANCE AND ACHIEVEMENTS
# ==============================================================================
elif page == "6. Performance and Achievements":
    st.title("6. Performance and Achievements")
    st.caption("KPI tracking, appraisals, awards, and employee recognition.")

    perf_df = (
        query_df(
            """
            SELECT p.*, o.organization_name
            FROM performance_reviews p
            JOIN organizations o ON p.organization_id = o.organization_id
            WHERE p.organization_id = ?
            ORDER BY p.review_id DESC
            """,
            (active_org_id,),
        )
        if active_org_id
        else query_df(
            """
            SELECT p.*, o.organization_name
            FROM performance_reviews p
            JOIN organizations o ON p.organization_id = o.organization_id
            ORDER BY p.review_id DESC
            """
        )
    )

    ach_df = (
        query_df(
            """
            SELECT a.*, o.organization_name
            FROM employee_achievements a
            JOIN organizations o ON a.organization_id = o.organization_id
            WHERE a.organization_id = ?
            ORDER BY a.achievement_id DESC
            """,
            (active_org_id,),
        )
        if active_org_id
        else query_df(
            """
            SELECT a.*, o.organization_name
            FROM employee_achievements a
            JOIN organizations o ON a.organization_id = o.organization_id
            ORDER BY a.achievement_id DESC
            """
        )
    )

    tab_kpi, tab_rec = st.tabs(["KPI Tracking & Appraisals", "Awards & Recognition"])

    with tab_kpi:
        with st.form("perf_form", clear_on_submit=True):
            p1, p2, p3, p4 = st.columns(4)
            chosen_org = p1.selectbox("Organization *", list(org_map.keys()))
            emp_id_val = p2.text_input("Employee ID *", value="EMP001")
            emp_name_val = p3.text_input("Employee Name *", value="Priya Sharma")
            period_val = p4.text_input("Review Cycle / Period *", value=f"Q4 {date.today().year}")

            p5, p6, p7 = st.columns(3)
            kpi_pct = p5.number_input("KPI Achievement (%)", min_value=0.0, max_value=150.0, value=92.0, step=1.0)
            rating_val = p6.number_input("Appraisal Rating (1.0 - 5.0)", min_value=1.0, max_value=5.0, value=4.3, step=0.1)
            reviewer_val = p7.text_input("Reviewer", value="HR Lead")

            notes_val = st.text_input("Appraisal / KPI Notes")

            if st.form_submit_button("Save Appraisal"):
                if not emp_id_val.strip() or not emp_name_val.strip():
                    st.error("Employee ID and Employee Name are required.")
                else:
                    p_org_id = org_map[chosen_org]
                    with get_connection() as conn:
                        conn.execute(
                            """
                            INSERT INTO performance_reviews (
                                organization_id, employee_identifier, employee_name, review_period,
                                kpi_target_ach_pct, appraisal_rating, reviewer_name, status, notes
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, 'Completed', ?)
                            """,
                            (
                                p_org_id,
                                emp_id_val.strip(),
                                emp_name_val.strip(),
                                period_val.strip(),
                                float(kpi_pct),
                                float(rating_val),
                                reviewer_val.strip() or None,
                                notes_val.strip() or None,
                            ),
                        )
                        conn.commit()
                    log_audit("Performance & Achievements", f"Logged appraisal for {emp_name_val.strip()} ({period_val.strip()})", p_org_id)
                    st.success("Appraisal saved.")
                    st.rerun()

        st.subheader("KPI & Appraisal Records")
        if not perf_df.empty:
            st.dataframe(perf_df, use_container_width=True, hide_index=True)
        else:
            st.info("No performance reviews logged yet.")

    with tab_rec:
        with st.form("ach_form", clear_on_submit=True):
            r1, r2, r3, r4 = st.columns(4)
            chosen_org_a = r1.selectbox("Organization *", list(org_map.keys()), key="ach_org")
            a_emp_id = r2.text_input("Employee ID *", value="EMP001", key="ach_eid")
            a_emp_name = r3.text_input("Employee Name *", value="Priya Sharma", key="ach_ename")
            a_title = r4.text_input("Award / Achievement Title *", placeholder="e.g., Star Performer")

            r5, r6, r7 = st.columns(3)
            a_cat = r5.selectbox("Category", ["Excellence Award", "Spot Recognition", "Milestone", "Certification"])
            a_date = r6.date_input("Award Date", value=date.today())
            a_by = r7.text_input("Recognized By", value="HR & Leadership")

            a_desc = st.text_input("Recognition Summary")

            if st.form_submit_button("Record Achievement"):
                if not a_title.strip():
                    st.error("Award / Achievement Title is required.")
                else:
                    a_org_id = org_map[chosen_org_a]
                    with get_connection() as conn:
                        conn.execute(
                            """
                            INSERT INTO employee_achievements (
                                organization_id, employee_identifier, employee_name, title,
                                category, award_date, recognized_by, description
                            )
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                a_org_id,
                                a_emp_id.strip(),
                                a_emp_name.strip(),
                                a_title.strip(),
                                a_cat,
                                a_date.isoformat(),
                                a_by.strip() or None,
                                a_desc.strip() or None,
                            ),
                        )
                        conn.commit()
                    log_audit("Performance & Achievements", f"Awarded '{a_title.strip()}' to {a_emp_name.strip()}", a_org_id)
                    st.success("Achievement recorded.")
                    st.rerun()

        st.subheader("Awards & Recognition Log")
        if not ach_df.empty:
            st.dataframe(ach_df, use_container_width=True, hide_index=True)
        else:
            st.info("No awards or achievements recorded yet.")


# ==============================================================================
# 7. HR ANALYTICS AND REPORTS
# ==============================================================================
elif page == "7. HR Analytics and Reports":
    st.title("7. HR Analytics and Reports")
    st.caption("Monthly, quarterly, and yearly workforce insights with Excel and PDF exports.")

    cadence = st.selectbox("Reporting Cadence", ["Monthly", "Quarterly", "Yearly"])

    emp_rep = query_df(
        "SELECT * FROM employees" + (" WHERE organization_id = ?" if active_org_id else ""),
        (active_org_id,) if active_org_id else (),
    )
    cw_rep = query_df(
        "SELECT * FROM contract_workers" + (" WHERE organization_id = ?" if active_org_id else ""),
        (active_org_id,) if active_org_id else (),
    )
    att_rep = query_df(
        "SELECT * FROM attendance_logs" + (" WHERE organization_id = ?" if active_org_id else ""),
        (active_org_id,) if active_org_id else (),
    )
    comp_rep = query_df(
        "SELECT * FROM compliance_records" + (" WHERE organization_id = ?" if active_org_id else ""),
        (active_org_id,) if active_org_id else (),
    )

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Direct Employees", len(emp_rep))
    m2.metric("Contract Workers", len(cw_rep))
    m3.metric("Attendance Entries", len(att_rep))
    m4.metric("Compliance Filings", len(comp_rep))

    if not att_rep.empty and "status" in att_rep.columns:
        st.subheader("Attendance Breakdown by Status")
        status_counts = att_rep["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        st.bar_chart(status_counts.set_index("Status"))

    st.subheader("Direct Employees Snapshot")
    st.dataframe(emp_rep, use_container_width=True, hide_index=True)

    # Export controls
    excel_bytes = build_excel_bytes(
        {
            "Direct_Employees": emp_rep,
            "Contract_Workers": cw_rep,
            "Attendance_Logs": att_rep,
            "Compliance_Records": comp_rep,
        }
    )
    summary_lines = [
        f"Cadence: {cadence}",
        f"Scope: {selected_org_label}",
        f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        f"Direct Employees: {len(emp_rep)} | Contract Workers: {len(cw_rep)}",
    ]
    doc_bytes, mime_type = build_pdf_or_report_bytes(
        title=f"Universal HR System — {cadence} HR Report",
        subtitle=f"Scope: {selected_org_label}",
        summary_lines=summary_lines,
        df=emp_rep,
    )

    d1, d2 = st.columns(2)
    d1.download_button(
        label=f"Download {cadence} Excel Workbook (.xlsx)",
        data=excel_bytes,
        file_name=f"hr_report_{cadence.lower()}_{date.today().isoformat()}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
    ext = "pdf" if mime_type == "application/pdf" else "txt"
    d2.download_button(
        label=f"Download {cadence} Report ({ext.upper()})",
        data=doc_bytes,
        file_name=f"hr_report_{cadence.lower()}_{date.today().isoformat()}.{ext}",
        mime=mime_type,
    )


# ==============================================================================
# 8. AUTHENTICATION AND DEPLOYMENT
# ==============================================================================
elif page == "8. Authentication and Deployment":
    st.title("8. Authentication and Deployment")
    st.caption("Configure active HR user role, organization access scope, audit trail, and production deployment.")

    with st.form("auth_session_form"):
        c1, c2, c3 = st.columns(3)
        user_input = c1.text_input("Active HR User", value=st.session_state["auth_user"])
        role_input = c2.selectbox(
            "Role / Permission Profile",
            ["Super Admin", "Org Admin", "Branch HR", "Compliance Lead", "Viewer"],
            index=["Super Admin", "Org Admin", "Branch HR", "Compliance Lead", "Viewer"].index(
                st.session_state["auth_role"]
            ),
        )
        lock_choices = {"Unrestricted (Switch Any Org)": None, **org_map}
        lock_label = c3.selectbox("Lock Session to Organization", list(lock_choices.keys()))

        if st.form_submit_button("Apply Session Settings"):
            st.session_state["auth_user"] = user_input.strip() or "HR User"
            st.session_state["auth_role"] = role_input
            st.session_state["locked_org_id"] = lock_choices[lock_label]
            log_audit("Authentication & Deployment", f"Updated session role to {role_input}", st.session_state["locked_org_id"])
            st.success("Session settings applied.")
            st.rerun()

    st.subheader("Audit & Activity Log")
    logs_df = query_df(
        "SELECT * FROM audit_logs" + (" WHERE organization_id = ?" if active_org_id else "") + " ORDER BY log_id DESC LIMIT 50",
        (active_org_id,) if active_org_id else (),
    )
    if not logs_df.empty:
        st.dataframe(logs_df, use_container_width=True, hide_index=True)
    else:
        st.info("No audit entries yet.")

    st.subheader("Production & GitHub Deployment Checklist")
    st.markdown(
        """
        * **Repository Hygiene**: Keep `database/hr_database_backup.db` safe; decide whether to track `database/hr_database.db` as sample demo data or move production credentials/secrets into Streamlit Secrets / environment variables.
        * **Production Database**: For multi-user production traffic beyond local SQLite, migrate persistence to PostgreSQL and enforce hashed credentials + MFA/SSO.
        * **Streamlit Community Cloud**: Push your code to GitHub, connect the repo in Streamlit Community Cloud, and point the entry file to `app.py`.
        """
    )