import pandas as pd
import streamlit as st

from src.components.footer import footer_dashboard
from src.components.header import header_dashboard
from src.database.db import (
    admin_login,
    get_admin_subjects,
    get_admin_teachers,
    get_admin_attendance,
)
from src.ui.base_layout import style_background_dashboard, style_base_layout


def admin_screen():
    style_background_dashboard()
    style_base_layout()
    st.markdown(
        """
        <style>
        .stApp [data-testid="stForm"] [data-baseweb="input"] {
            background-color: #F1F2F7 !important;
            border: 1px solid #C8CBD6 !important;
            border-radius: 0.65rem !important;
        }

        .stApp [data-testid="stForm"] [data-baseweb="input"] input {
            background-color: transparent !important;
            color: #24315B !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    if "admin_data" not in st.session_state:
        col1, col2 = st.columns(2, vertical_alignment="center", gap="xxlarge")
        with col1:
            header_dashboard()
        with col2:
            if st.button(
                "Go back to Home",
                type="secondary",
                key="admin_back_home",
                icon=":material/arrow_back:",
            ):
                st.session_state["login_type"] = None
                st.rerun()

        st.header("Administrator Login", text_alignment="center")
        st.space()

        with st.container(border=True):
            with st.form("admin_login_form", border=False):
                username = st.text_input("Username", key="admin_username")
                password = st.text_input(
                    "Password",
                    type="password",
                    key="admin_password",
                )
                submitted = st.form_submit_button(
                    "Login",
                    type="primary",
                    icon=":material/login:",
                    width="stretch",
                )

            if submitted:
                admin = admin_login(username, password)

                if admin:
                    st.session_state.admin_data = admin
                    st.rerun()
                else:
                    st.error("Invalid username or password.")

        with st.expander("Need help signing in?"):
            st.write("Usernames are case-sensitive.")
            st.write("Check that your administrator account is active.")
            st.write("If you still cannot sign in, contact the person who set up the account.")

        footer_dashboard()
        return

    admin = st.session_state.admin_data

    col1, col2 = st.columns(2, vertical_alignment="center", gap="xxlarge")
    with col1:
        header_dashboard()

    with col2:
        st.subheader(f"Welcome, {admin['name']}")
        st.caption("Administrator dashboard")
        if st.button("Logout", type="secondary", key="admin_logout", icon=":material/logout:"):
            st.session_state.pop("admin_data", None)
            st.session_state["login_type"] = None
            st.rerun()

    st.space()

    teachers = get_admin_teachers()
    subjects = get_admin_subjects()
    attendance_records = get_admin_attendance()

    tabs = st.tabs([
        "Overview",
        "Teachers and Subjects",
        "Students and Subjects",
        "Subject Rosters",
    ])

    with tabs[0]:
        enrolled_students = set()
        enrollment_count = 0

        for subject in subjects:
            enrollments = subject.get("subject_students") or []
            enrollment_count += len(enrollments)

            for enrollment in enrollments:
                student = enrollment.get("students") or {}
                student_id = student.get("student_id")
                if student_id is not None:
                    enrolled_students.add(student_id)

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Teachers", len(teachers), border=True)
        c2.metric("Subjects", len(subjects), border=True)
        c3.metric("Enrolled students", len(enrolled_students), border=True)
        c4.metric("Total enrollments", enrollment_count, border=True)

        st.subheader("Attendance analytics")

        attendance_rows = []
        for record in attendance_records:
            subject_info = record.get("subjects") or {}
            student_info = record.get("students") or {}
            timestamp = pd.to_datetime(
                record.get("timestamp"),
                errors="coerce",
                utc=True,
            )

            if pd.isna(timestamp):
                continue

            attendance_rows.append({
                "Timestamp": timestamp,
                "Date": timestamp.date(),
                "Subject": (
                    f"{subject_info.get('name', 'Unknown')} "
                    f"({subject_info.get('subject_code', '')})"
                ),
                "Student ID": record.get("student_id"),
                "Student": student_info.get("name", "Unknown"),
                "Present": bool(record.get("is_present")),
            })

        attendance_df = pd.DataFrame(attendance_rows)

        if attendance_df.empty:
            st.info("No attendance records yet.")
        else:
            first_date = attendance_df["Date"].min()
            last_date = attendance_df["Date"].max()

            filter_col1, filter_col2 = st.columns([1, 2], gap="medium")
            with filter_col1:
                subject_options = ["All subjects"] + sorted(
                    attendance_df["Subject"].unique().tolist()
                )
                selected_subject = st.selectbox(
                    "Filter by subject",
                    subject_options,
                )

            with filter_col2:
                date_range = st.date_input(
                    "Date range (UTC)",
                    value=(first_date, last_date),
                    min_value=first_date,
                    max_value=last_date,
                )

            filtered_df = attendance_df.copy()

            if selected_subject != "All subjects":
                filtered_df = filtered_df[
                    filtered_df["Subject"] == selected_subject
                ]

            if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
                filtered_df = filtered_df[
                    (filtered_df["Date"] >= date_range[0])
                    & (filtered_df["Date"] <= date_range[1])
                ]

            attendance_rate = (
                filtered_df["Present"].mean() * 100
                if not filtered_df.empty
                else 0
            )
            session_count = (
                filtered_df[["Subject", "Timestamp"]]
                .drop_duplicates()
                .shape[0]
            )

            c1, c2, c3 = st.columns(3)
            c1.metric("Attendance rate", f"{attendance_rate:.1f}%", border=True)
            c2.metric("Sessions", session_count, border=True)
            c3.metric(
                "Students in records",
                filtered_df["Student ID"].nunique(),
                border=True,
            )

            if not filtered_df.empty:
                subject_rates = (
                    filtered_df.groupby("Subject")["Present"]
                    .mean()
                    .mul(100)
                    .rename("Attendance rate (%)")
                )
                daily_rates = (
                    filtered_df.groupby("Date")["Present"]
                    .mean()
                    .mul(100)
                    .rename("Attendance rate (%)")
                )

                chart_col1, chart_col2 = st.columns(2, gap="medium")
                subject_chart_height = max(
                    280,
                    min(560, len(subject_rates) * 38 + 100),
                )
                with chart_col1:
                    with st.container(border=True):
                        st.markdown("**Attendance rate by subject**")
                        st.bar_chart(
                            subject_rates,
                            horizontal=True,
                            x_label="Attendance rate (%)",
                            y_label="Subject",
                            color="#5865F2",
                            width="stretch",
                            height=subject_chart_height,
                        )

                with chart_col2:
                    with st.container(border=True):
                        st.markdown("**Daily attendance trend**")
                        st.line_chart(
                            daily_rates,
                            x_label="Date",
                            y_label="Attendance rate (%)",
                            color="#5865F2",
                            width="stretch",
                            height=320,
                        )

                with st.container(border=True):
                    st.markdown("**Filtered attendance records**")
                    st.dataframe(
                        filtered_df[
                            ["Timestamp", "Subject", "Student ID", "Student", "Present"]
                        ],
                        hide_index=True,
                        width="stretch",
                    )
                attendance_export = filtered_df[
                    ["Timestamp", "Subject", "Student ID", "Student", "Present"]
                ].copy()
                attendance_export["Timestamp"] = attendance_export["Timestamp"].astype(str)

                st.download_button(
                    "Download filtered attendance CSV",
                    data=attendance_export.to_csv(index=False).encode("utf-8-sig"),
                    file_name="attendance_records.csv",
                    mime="text/csv",
                    key="admin_attendance_csv",
                )
            else:
                st.info("No attendance records match these filters.")



    with tabs[1]:
        subjects_by_teacher = {}

        for subject in subjects:
            teacher = subject.get("teachers") or {}
            teacher_id = teacher.get("teacher_id")

            if teacher_id is not None:
                label = f"{subject.get('name', '')} ({subject.get('subject_code', '')})"
                subjects_by_teacher.setdefault(teacher_id, []).append(label)

        teacher_rows = []
        for teacher in teachers:
            teacher_rows.append({
                "Teacher": teacher.get("name", ""),
                "Username": teacher.get("username", ""),
                "Subjects": ", ".join(
                    subjects_by_teacher.get(teacher.get("teacher_id"), [])
                ),
            })

        if teacher_rows:
            with st.container(border=True):
                st.dataframe(
                    pd.DataFrame(teacher_rows),
                    hide_index=True,
                    width="stretch",
                )
        else:
            st.info("No teachers found.")



    with tabs[2]:
        students_by_id = {}

        for subject in subjects:
            subject_label = (
                f"{subject.get('name', 'Subject')} "
                f"({subject.get('subject_code', '')})"
            )

            for enrollment in subject.get("subject_students") or []:
                student = enrollment.get("students") or {}
                student_id = student.get("student_id")

                if student_id is None:
                    continue

                student_row = students_by_id.setdefault(
                    student_id,
                    {
                        "Name": student.get("name") or "",
                        "Subjects": set(),
                    },
                )
                student_row["Subjects"].add(subject_label)

        student_subject_rows = [
            {
                "Student ID": student_id,
                "Name": student["Name"],
                "Subject count": len(student["Subjects"]),
                "Subjects": ", ".join(sorted(student["Subjects"])),
            }
            for student_id, student in students_by_id.items()
        ]

        search = st.text_input(
            "Search by student name or ID",
            key="admin_student_subject_search",
        )
        search_text = search.strip().casefold()

        if search_text:
            student_subject_rows = [
                row for row in student_subject_rows
                if search_text in row["Name"].casefold()
                or search_text in str(row["Student ID"])
            ]

        student_subject_rows.sort(key=lambda row: row["Name"].casefold())

        if student_subject_rows:
            with st.container(border=True):
                st.dataframe(
                    pd.DataFrame(student_subject_rows),
                    hide_index=True,
                    width="stretch",
                )
        else:
            st.info("No enrolled students match this search.")

    with tabs[3]:
        if not subjects:
            st.info("No subjects found.")
        else:
            subject_options = {
                f"{subject.get('name', 'Subject')} — "
                f"{subject.get('subject_code', '')} "
                f"({subject.get('section', '')})": subject
                for subject in subjects
            }

            selected_label = st.selectbox(
                "Select a subject",
                list(subject_options.keys()),
                key="admin_roster_subject",
            )
            selected_subject = subject_options[selected_label]
            selected_subject_id = selected_subject["subject_id"]

            enrollments = selected_subject.get("subject_students") or []
            attendance_by_student = {}

            for record in attendance_records:
                if record.get("subject_id") != selected_subject_id:
                    continue

                student_id = record.get("student_id")
                stats = attendance_by_student.setdefault(
                    student_id,
                    {"sessions": 0, "present": 0},
                )
                stats["sessions"] += 1
                stats["present"] += int(bool(record.get("is_present")))

            student_rows = []
            for enrollment in enrollments:
                student = enrollment.get("students") or {}
                student_id = student.get("student_id")

                if student_id is None:
                    continue

                stats = attendance_by_student.get(
                    student_id,
                    {"sessions": 0, "present": 0},
                )
                sessions = stats["sessions"]
                rate = (
                    f"{(stats['present'] / sessions) * 100:.1f}%"
                    if sessions
                    else "No records"
                )

                student_rows.append({
                    "Student ID": student_id,
                    "Name": student.get("name") or "",
                    "Sessions recorded": sessions,
                    "Present": stats["present"],
                    "Attendance rate": rate,
                })

            search = st.text_input("Search by student name or ID")
            search_text = search.strip().casefold()

            if search_text:
                student_rows = [
                    row for row in student_rows
                    if search_text in row["Name"].casefold()
                    or search_text in str(row["Student ID"])
                ]

            student_rows.sort(key=lambda row: row["Name"].casefold())
            st.caption(f"{len(student_rows)} student(s) shown")

            if student_rows:
                roster_df = pd.DataFrame(student_rows)

                with st.container(border=True):
                    with st.form("admin_login_form", border=False):
                        username = st.text_input("Username", key="admin_username")
                        password = st.text_input(
                            "Password",
                            type="password",
                            key="admin_password",
                        )
                        submitted = st.form_submit_button(
                            "Login",
                            type="primary",
                            icon=":material/login:",
                            width="stretch",
                        )

                    if submitted:
                        username = username.strip()

                        if not username or not password:
                            st.warning("Enter both your username and password.")
                        else:
                            with st.spinner("Checking your credentials..."):
                                admin = admin_login(username, password)

                            if admin:
                                st.session_state.admin_data = admin
                                st.rerun()
                            else:
                                st.error("Invalid username or password.")
            else:
                st.info("No students match this subject and search.")

    footer_dashboard()
