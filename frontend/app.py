
import streamlit as st

from frontend.components.api_client import (
    login_user,
    get_user_role,
)

from frontend.pages.dashboard import render_dashboard
from frontend.pages.explainability import render_explainability
from frontend.pages.customers import render_customers
from frontend.pages.analytics import render_analytics


# ==========================================================
# PAGE CONFIGURATION
# ==========================================================

st.set_page_config(
    page_title="ChurnGuard AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ==========================================================
# SESSION STATE
# ==========================================================

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "user_email" not in st.session_state:
    st.session_state.user_email = None

if "user_role" not in st.session_state:
    st.session_state.user_role = None


# ==========================================================
# APPLICATION STYLING
# ==========================================================

st.markdown(
    """
    <style>
    [data-testid="stSidebar"] {
        background-color: #111827;
    }

    [data-testid="stSidebar"] * {
        color: #f8fafc;
    }

    .main-header {
        font-size: 30px;
        font-weight: 800;
        color: #2563eb;
        margin-bottom: 0;
    }

    .main-subtitle {
        color: #94a3b8;
        font-size: 13px;
        margin-top: 4px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==========================================================
# LOGIN PAGE
# ==========================================================

if not st.session_state.access_token:

    st.markdown(
        '<div class="main-header">ChurnGuard AI</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="main-subtitle">'
        'Customer Churn Intelligence & Prediction Platform'
        '</div>',
        unsafe_allow_html=True,
    )

    st.divider()

    left, center, right = st.columns([1, 1.2, 1])

    with center:

        st.subheader("Welcome back")

        st.caption(
            "Sign in to access your analytics workspace."
        )

        with st.form("login_form"):

            email = st.text_input("Email address")

            password = st.text_input(
                "Password",
                type="password",
            )

            submitted = st.form_submit_button(
                "Sign in",
                use_container_width=True,
            )

        if submitted:

            if not email or not password:

                st.error(
                    "Enter your email and password."
                )

            else:

                with st.spinner("Authenticating..."):

                    result, error = login_user(
                        email,
                        password,
                    )

                if error:

                    st.error(error)

                else:

                    token = result["access_token"]

                    role, role_error = get_user_role(token)

                    if role_error:

                        st.error(role_error)

                    else:

                        st.session_state.access_token = token
                        st.session_state.user_email = email
                        st.session_state.user_role = role

                        st.rerun()


# ==========================================================
# AUTHENTICATED APPLICATION
# ==========================================================

else:

    with st.sidebar:

        st.markdown("## ChurnGuard AI")

        st.caption("INTELLIGENCE PLATFORM")

        st.divider()

        st.markdown("**WORKSPACE**")

        st.caption(
            st.session_state.user_email
        )

        role_labels = {
            "admin": "Administrator",
            "data_scientist": "Data Scientist",
            "retention_manager": "Retention Manager",
        }

        current_role = st.session_state.user_role

        st.caption(
            f"Role: {role_labels.get(current_role, 'Unknown')}"
        )

        st.divider()

        if st.button(
            "Sign out",
            use_container_width=True,
        ):

            st.session_state.access_token = None
            st.session_state.user_email = None
            st.session_state.user_role = None

            st.session_state.pop("shap_result", None)
            st.session_state.pop("customer_shap_result", None)
            st.session_state.pop("customer_shap_customer_id", None)

            st.rerun()

    # ======================================================
    # NAVIGATION PAGES
    # ======================================================

    dashboard_page = st.Page(
        render_dashboard,
        title="Dashboard",
        icon="📊",
        default=True,
    )

    analytics_page = st.Page(
        render_analytics,
        title="Prediction Analytics",
        icon=":material/analytics:",
    )

    customers_page = st.Page(
        render_customers,
        title="Customer Management",
        icon="👥",
    )

    explainability_page = st.Page(
        render_explainability,
        title="Explainable AI",
        icon="🧠",
    )

    # ======================================================
    # NAVIGATION
    # ======================================================

    navigation = st.navigation(
        [
            dashboard_page,
            analytics_page,
            customers_page,
            explainability_page,
        ]
    )

    navigation.run()
