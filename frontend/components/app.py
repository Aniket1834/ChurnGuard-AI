
import streamlit as st

from frontend.components.api_client import login_user


st.set_page_config(
    page_title="ChurnGuard AI",
    page_icon="📊",
    layout="wide"
)

st.title("ChurnGuard AI")
st.subheader("Customer Churn Intelligence Platform")

st.markdown("---")

# Initialize session state
if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "user_email" not in st.session_state:
    st.session_state.user_email = None


# Login screen
if not st.session_state.access_token:

    st.subheader("Sign in")

    with st.form("login_form"):
        email = st.text_input(
            "Email address",
            placeholder="Enter your registered email"
        )

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button(
            "Login",
            use_container_width=True
        )

    if submitted:
        if not email or not password:
            st.error("Please enter both email and password.")

        else:
            with st.spinner("Authenticating..."):
                result, error = login_user(email, password)

            if error:
                st.error(error)

            else:
                st.session_state.access_token = result["access_token"]
                st.session_state.user_email = email

                st.success("Login successful.")
                st.rerun()


# Authenticated screen
else:

    st.success(
        f"Logged in as {st.session_state.user_email}"
    )

    st.info(
        "Authentication successful. "
        "The Explainable AI dashboard will be added next."
    )

    if st.button("Logout"):
        st.session_state.access_token = None
        st.session_state.user_email = None
        st.rerun()
