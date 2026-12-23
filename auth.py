import os
import sys
from pathlib import Path

import streamlit as st


def require_role(role):
    if st.session_state.get("role") != role:
        st.warning(f"This page is for {role} users. Please log in first.")
        st.page_link("app.py", label="Go to login", icon="🔐")
        st.stop()


def student_login():
    name = st.text_input("Student name", key="login_student_name")
    usn = st.text_input("USN", key="login_student_usn")
    if st.button("Student login", type="primary", icon=":material/login:", width="stretch"):
        if len(name.strip()) < 2 or not usn.strip():
            st.error("Enter a valid student name and USN.")
        else:
            st.session_state.role = "student"
            st.session_state.student_name = name.strip()
            st.session_state.student_usn = usn.strip().upper()
            st.rerun()


def admin_login():
    username = st.text_input("Administrator username")
    password = st.text_input("Administrator password", type="password")
    if st.button("Administrator login", type="primary", icon=":material/admin_panel_settings:", width="stretch"):
        expected_username = os.getenv("CANTEEN_ADMIN_USERNAME", "admin")
        expected_password = os.getenv("CANTEEN_ADMIN_PASSWORD", "admin123")
        if username == expected_username and password == expected_password:
            st.session_state.role = "admin"
            st.rerun()
        else:
            st.error("Invalid administrator credentials.")
