
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components.api_client import (
    get_customers,
    get_prediction_summary,
)


def render_dashboard():

    token = st.session_state.access_token

    # HEADER
    header_col1, header_col2 = st.columns([5, 1])

    with header_col1:
        st.title("Dashboard")
        st.caption(
            "Customer churn intelligence, prediction performance "
            "and customer risk overview."
        )

    with header_col2:
        if st.button("Refresh Data", use_container_width=True):
            st.rerun()

    # LOAD DATA
    with st.spinner("Loading dashboard data..."):
        summary, summary_error = get_prediction_summary(token)
        customers, customers_error = get_customers(token)

    if summary_error:
        st.error(summary_error)

    if customers_error:
        st.error(customers_error)

    if summary is None:
        st.warning("Prediction statistics are unavailable.")
        return

    if customers is None:
        customers = []

    # METRICS
    total = summary.get("total_predictions", 0)
    churn = summary.get("predicted_churn", 0)
    no_churn = summary.get("predicted_no_churn", 0)

    low = summary.get("low_risk", 0)
    medium = summary.get("medium_risk", 0)
    high = summary.get("high_risk", 0)

    avg_probability = (
        summary.get("average_churn_probability", 0) * 100
    )

    st.subheader("Prediction Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Predictions", f"{total:,}")
    c2.metric("Predicted Churn", f"{churn:,}")
    c3.metric("No Churn", f"{no_churn:,}")
    c4.metric(
        "Average Churn Probability",
        f"{avg_probability:.1f}%",
    )

    st.divider()

    # CHURN AND RISK CHARTS
    st.subheader("Analytics & Risk Intelligence")

    chart1, chart2 = st.columns(2)

    with chart1:
        st.markdown("**Churn Prediction Distribution**")

        churn_df = pd.DataFrame({
            "Prediction": ["Predicted Churn", "No Churn"],
            "Customers": [churn, no_churn],
        })

        fig_churn = px.pie(
            churn_df,
            names="Prediction",
            values="Customers",
            hole=0.65,
            title="Churn vs Retained",
        )

        fig_churn.update_layout(
            height=350,
            margin=dict(t=55, b=15, l=15, r=15),
            legend_title_text="",
        )

        st.plotly_chart(
            fig_churn,
            use_container_width=True,
        )

    with chart2:
        st.markdown("**Customer Risk Distribution**")

        risk_df = pd.DataFrame({
            "Risk Level": ["Low", "Medium", "High"],
            "Predictions": [low, medium, high],
        })

        fig_risk = px.bar(
            risk_df,
            x="Risk Level",
            y="Predictions",
            color="Risk Level",
            text="Predictions",
            color_discrete_map={
                "Low": "#16A34A",
                "Medium": "#F59E0B",
                "High": "#DC2626",
            },
            title="Predictions by Risk Level",
        )

        fig_risk.update_layout(
            height=350,
            showlegend=False,
            margin=dict(t=55, b=15, l=15, r=15),
        )

        st.plotly_chart(
            fig_risk,
            use_container_width=True,
        )

    st.divider()

    # CUSTOMER TABLE
    st.subheader("Customer Intelligence")

    if not customers:
        st.info("No customer records available.")
        return

    customer_df = pd.DataFrame(customers)

    # FILTER CONTROLS
    filter1, filter2 = st.columns([2, 1])

    with filter1:
        search = st.text_input(
            "Search Customer",
            placeholder="Enter customer ID...",
        )

    with filter2:
        active_filter = st.selectbox(
            "Account Status",
            ["All", "Active", "Inactive"],
        )

    filtered_df = customer_df.copy()

    if "customer_id" in filtered_df.columns and search:
        filtered_df = filtered_df[
            filtered_df["customer_id"]
            .astype(str)
            .str.contains(search, case=False, na=False)
        ]

    if "is_active" in filtered_df.columns:
        if active_filter == "Active":
            filtered_df = filtered_df[
                filtered_df["is_active"] == True
            ]
        elif active_filter == "Inactive":
            filtered_df = filtered_df[
                filtered_df["is_active"] == False
            ]

    st.caption(
        f"Showing {len(filtered_df):,} of "
        f"{len(customer_df):,} API-returned records."
    )

    display_columns = [
        "id",
        "customer_id",
        "gender",
        "tenure",
        "contract",
        "monthly_charges",
        "is_active",
    ]

    available_columns = [
        column
        for column in display_columns
        if column in filtered_df.columns
    ]

    st.dataframe(
        filtered_df[available_columns],
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "ChurnGuard AI | Customer Churn Intelligence Platform"
    )
