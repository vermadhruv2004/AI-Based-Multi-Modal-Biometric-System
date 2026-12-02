import streamlit as st

from src.ui.base_layout import style_background_dashboard, style_base_layout

from src.components.header import header_dashboard
from src.components.footer import footer_dashboard
from PIL import Image
import numpy as np
from src.pipelines.face_pipeline import predict_attendance, get_face_embeddings, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding
from src.database.db import (
    get_all_students,
    create_student,
    get_student_subjects,
    get_student_attendance,
    unenroll_student_to_subject,
    student_login,
    set_student_credentials,
)
import time

from src.components.dialog_enroll import enroll_dialog
from src.components.subject_card import subject_card

def student_dashboard():
    student_data = st.session_state.student_data
    student_id = student_data['student_id']
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        st.subheader(f"""Welcome, {student_data['name']} """)
        if st.button("Logout", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['is_logged_in'] = False
            del st.session_state.student_data 
            st.rerun()

    with st.expander("Set or change login credentials"):
        st.caption("Enter your current username to keep it, or choose a new one.")
        with st.form("student_credentials_form", border=False):
            new_username = st.text_input(
                "Username",
                key="existing_student_username",
            )
            new_password = st.text_input(
                "Password",
                type="password",
                key="existing_student_password",
            )
            submitted = st.form_submit_button(
                "Save login credentials",
                type="primary",
                width="stretch",
            )

        if submitted:
            if not new_username.strip() or not new_password:
                st.warning("Enter both a username and password.")
            else:
                try:
                    set_student_credentials(
                        student_id,
                        new_username,
                        new_password,
                    )
                    st.session_state.student_data["username"] = new_username.strip()
                    st.toast("Login credentials saved.")
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))

    st.space()

    c1, c2 =st.columns(2)
    with c1:
        st.header('Your Enrolled Subjects')
    with c2:
        if st.button('Enroll in Subject', type='primary', width='stretch'):
            enroll_dialog()


    st.divider()


    with st.spinner('Loading your enrolled subjects..'):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map = {}

    for log in logs:
        sid = log['subject_id']

        if sid not in stats_map:
            stats_map[sid] = {"total":0, "attended": 0}

        stats_map[sid]['total'] +=1

        if log.get('is_present'):
            stats_map[sid]['attended'] += 1


    cols = st.columns(2)
    for i, sub_node in enumerate(subjects):
        sub = sub_node['subjects']
        sid = sub['subject_id']


        stats = stats_map.get(sid,{"total":0, "attended": 0} )
        def unenroll_button():
                if st.button(
                    "Unenroll from tihs course",
                    type='tertiary',
                    width='stretch',
                    icon=':material/delete_forever:',
                    key=f"unenroll_{sid}_{i}",
                ):
                    unenroll_student_to_subject(student_id, sid)
                    st.toast(f"Unenrolled from {sub['name']} successfully!")
                    st.rerun()

        with cols[i % 2]:

            subject_card(
                name = sub['name'],
                code =sub['subject_code'],
                section = sub['section'],
                stats = [
                    ('📅', 'Total', stats['total']),
                    ('✅', 'Attended', stats['attended']),
                ],
                footer_callback=unenroll_button
            )
    footer_dashboard()


def student_screen():


    style_background_dashboard()
    style_base_layout()


    if "student_data" in st.session_state:
        student_dashboard()
        return
    
    c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')
    with c1:
        header_dashboard()
    with c2:
        if st.button("Go back to Home", type='secondary', key='loginbackbtn', shortcut="control+backspace"):
            st.session_state['login_type'] = None
            st.rerun()

    login_method = st.segmented_control(
        "Student login method",
        ["Face ID", "Username and password"],
        default="Face ID",
    )

    if login_method == "Username and password":
        st.header("Login with username and password", text_alignment="center")

        with st.container(border=True):
            with st.form("student_password_login", border=False):
                username = st.text_input(
                    "Username",
                    key="student_username_login",
                )
                password = st.text_input(
                    "Password",
                    type="password",
                    key="student_password_login",
                )
                submitted = st.form_submit_button(
                    "Login",
                    type="primary",
                    width="stretch",
                )

            if submitted:
                if not username.strip() or not password:
                    st.warning("Enter both your username and password.")
                else:
                    student = student_login(username, password)

                    if student:
                        st.session_state.student_data = student
                        st.session_state.user_role = "student"
                        st.session_state.is_logged_in = True
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

        footer_dashboard()
        return

    st.header('Login using FaceID', text_alignment='center')
    st.space()
    st.space()
    
    show_registration = False

    photo_method = st.radio(
        "Choose how to provide your photo",
        ["Take a photo", "Upload a photo"],
        horizontal=True,
    )

    if photo_method == "Take a photo":
        photo_source = st.camera_input("Position your face in the center")
    else:
        photo_source = st.file_uploader(
            "Upload a clear, front-facing photo",
            type=["jpg", "jpeg", "png"],
        )

    if photo_source:
        img = np.array(Image.open(photo_source).convert("RGB"))

        with st.spinner('AI is scanning..'):
            detected, all_ids, num_faces = predict_attendance(img)

            if num_faces == 0:
                st.warning('Face not found!')
            elif num_faces >1:
                st.warning('Multiple faces found')
            else:
                if detected:
                    student_id = list(detected.keys())[0]
                    all_students = get_all_students()
                    student = next((s for s in all_students if s['student_id']==student_id), None)

                    if student:
                        st.session_state.is_logged_in = True
                        st.session_state.user_role = 'student'
                        st.session_state.student_data = {
                            "student_id": student["student_id"],
                            "name": student["name"],
                            "username": student.get("username"),
                        }
                        st.toast(f"Welcome Back {student['name']}")
                        time.sleep(1)
                        st.rerun()
                else:
                    st.info('Face not recognized! You might be a new student!')
                    show_registration = True
    if show_registration:
        with st.container(border=True):
            st.header('Register new Profile')
            new_name = st.text_input("Enter your name", placeholder='E.g. Hamza Rizvi')
            new_username = st.text_input(
                "Choose a username",
                key="new_student_username",
            )
            new_password = st.text_input(
                "Create a password",
                type="password",
                key="new_student_password",
            )

            st.subheader('Optional : Voice Enrollment')
            st.info("Enroll your for voice only attendance")


            audio_data = None

            try:
                audio_data = st.audio_input('Record a short phrase like I am present, My name is Akash.')
            except Exception:
                st.error('Audio Data failed!')

            if st.button('Create Account', type='primary'):
                if new_name and new_username and new_password:
                    with st.spinner('Creating profile..'):
                        img = np.array(Image.open(photo_source).convert("RGB"))
                        encodings= get_face_embeddings(img)
                        if encodings:
                            face_emb = encodings[0].tolist()

                            voice_emb = None
                            if audio_data:
                                voice_emb = get_voice_embedding(audio_data.read())

                            try:
                                response_data = create_student(
                                    new_name,
                                    face_embedding=face_emb,
                                    voice_embedding=voice_emb,
                                    username=new_username,
                                    password=new_password,
                                )
                            except ValueError as e:
                                st.error(str(e))
                                response_data = None

                            if response_data:
                                train_classifier()
                                st.session_state.is_logged_in = True
                                st.session_state.user_role = 'student'
                                created_student = response_data[0]
                                st.session_state.student_data = {
                                    "student_id": created_student["student_id"],
                                    "name": created_student["name"],
                                    "username": created_student.get("username"),
                                }
                                st.toast(f"Profile Created! Hi {new_name}!")
                                time.sleep(1)
                                st.rerun()
                        else:
                            st.error('Couldnt capture your facial features for registration')

                else:
                    st.warning('Please enter your name, username, and password!')


        
    footer_dashboard()
