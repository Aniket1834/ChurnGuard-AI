
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components.api_client import (
    get_prediction_summary,
    get_all_predictions,
    get_risk_dashboard,
    get_risk_customers,
)


def render_analytics():

    token = st.session_state.access_token

    # ======================================================
    # HEADER
    # ======================================================

    header_col1, header_col2 = st.columns([5, 1])

    with header_col1:
        st.title("Prediction Analytics")
        st.caption(
            "Advanced churn prediction analytics, customer risk "
            "segmentation and prediction intelligence."
        )

    with header_col2:
        if st.button("Refresh Data", use_container_width=True):
            st.rerun()

    # ======================================================
    # LOAD DATA
    # ======================================================

    with st.spinner("Loading prediction analytics..."):

        summary, summary_error = get_prediction_summary(token)
        risk_dashboard, risk_error = get_risk_dashboard(token)
        predictions, predictions_error = get_all_predictions(
            token=token,
            skip=0,
            limit=500,
        )

    if summary_error:
        st.error(summary_error)

    if risk_error:
        st.error(risk_error)

    if predictions_error:
        st.error(predictions_error)

    if summary is None:
        st.warning("Prediction statistics are unavailable.")
        return

    if risk_dashboard is None:
        risk_dashboard = {}

    if predictions is None:
        predictions = []

    prediction_df = pd.DataFrame(predictions)

    if not prediction_df.empty:

        prediction_df["predicted_at"] = pd.to_datetime(
            prediction_df["predicted_at"],
            errors="coerce",
        )

        prediction_df["churn_probability_percent"] = (
            pd.to_numeric(
                prediction_df["churn_probability"],
                errors="coerce",
            ) * 100
        )

        prediction_df["prediction_date"] = (
            prediction_df["predicted_at"].dt.date
        )

    # ======================================================
    # SECTION 1: OVERVIEW
    # ======================================================

    st.subheader("Prediction Overview")

    total = summary.get("total_predictions", 0)
    churn = summary.get("predicted_churn", 0)
    no_churn = summary.get("predicted_no_churn", 0)

    average_probability = (
        summary.get("average_churn_probability", 0) * 100
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Predictions", f"{total:,}")
    c2.metric("Predicted Churn", f"{churn:,}")
    c3.metric("Predicted No Churn", f"{no_churn:,}")
    c4.metric(
        "Average Churn Probability",
        f"{average_probability:.2f}%",
    )

    st.divider()

    # ======================================================
    # SECTION 2: CUSTOMER RISK INTELLIGENCE
    # ======================================================

    st.subheader("Customer Risk Intelligence")

    total_customers = risk_dashboard.get("total_customers", 0)
    low = risk_dashboard.get("low_risk", 0)
    medium = risk_dashboard.get("medium_risk", 0)
    high = risk_dashboard.get("high_risk", 0)

    r1, r2, r3, r4 = st.columns(4)

    r1.metric("Customers with Predictions", f"{total_customers:,}")
    r2.metric("Low Risk", f"{low:,}")
    r3.metric("Medium Risk", f"{medium:,}")
    r4.metric("High Risk", f"{high:,}")

    risk_distribution = risk_dashboard.get(
        "risk_distribution", []
    )

    if risk_distribution:

        risk_df = pd.DataFrame(risk_distribution)

        chart1, chart2 = st.columns(2)

        with chart1:

            st.markdown("**Customer Risk Distribution**")

            fig = px.pie(
                risk_df,
                names="risk_level",
                values="customer_count",
                hole=0.60,
                color="risk_level",
                color_discrete_map={
                    "Low": "#16A34A",
                    "Medium": "#F59E0B",
                    "High": "#DC2626",
                },
            )

            fig.update_layout(height=350)

            st.plotly_chart(fig, use_container_width=True)

        with chart2:

            st.markdown(
                "**Average Churn Probability by Risk Category**"
            )

            risk_df["average_probability_percent"] = (
                risk_df["average_churn_probability"] * 100
            )

            fig = px.bar(
                risk_df,
                x="risk_level",
                y="average_probability_percent",
                color="risk_level",
                text="average_probability_percent",
                color_discrete_map={
                    "Low": "#16A34A",
                    "Medium": "#F59E0B",
                    "High": "#DC2626",
                },
                labels={
                    "risk_level": "Risk Level",
                    "average_probability_percent":
                        "Average Churn Probability (%)",
                },
            )

            fig.update_traces(
                texttemplate="%{text:.2f}%",
                textposition="outside",
            )

            fig.update_layout(
                height=350,
                showlegend=False,
            )

            st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No risk distribution is available.")

    st.divider()

    # ======================================================
    # SECTION 3: DATE RANGE FILTER
    # ======================================================

    st.subheader("Prediction Date Filter")

    if prediction_df.empty or prediction_df["prediction_date"].dropna().empty:

        st.info("No dated prediction records are available.")
        filtered_df = prediction_df.copy()

    else:

        available_dates = prediction_df["prediction_date"].dropna()

        minimum_date = available_dates.min()
        maximum_date = available_dates.max()

        date_col1, date_col2 = st.columns(2)

        with date_col1:
            start_date = st.date_input(
                "Start Date",
                value=minimum_date,
                min_value=minimum_date,
                max_value=maximum_date,
                key="analytics_start_date",
            )

        with date_col2:
            end_date = st.date_input(
                "End Date",
                value=maximum_date,
                min_value=minimum_date,
                max_value=maximum_date,
                key="analytics_end_date",
            )

        if start_date > end_date:

            st.error("Start date cannot be later than end date.")
            filtered_df = prediction_df.iloc[0:0].copy()

        else:

            filtered_df = prediction_df[
                (prediction_df["prediction_date"] >= start_date)
                & (prediction_df["prediction_date"] <= end_date)
            ].copy()

        st.caption(
            f"Selected period: {start_date} to {end_date} | "
            f"{len(filtered_df):,} matching prediction records."
        )

    st.divider()

    # ======================================================
    # SECTION 4: PREDICTION ACTIVITY
    # ======================================================

    st.subheader("Prediction Activity Over Time")

    if not filtered_df.empty:

        activity_df = (
            filtered_df.groupby("prediction_date")
            .size()
            .reset_index(name="prediction_count")
        )

        fig = px.line(
            activity_df,
            x="prediction_date",
            y="prediction_count",
            markers=True,
            title="Daily Prediction Activity",
        )

        fig.update_layout(
            height=350,
            xaxis_title="Date",
            yaxis_title="Number of Predictions",
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("No predictions found for the selected dates.")

    # ======================================================
    # SECTION 5: ADVANCED CHURN TRENDS
    # ======================================================

    st.subheader("Advanced Churn Trends")

    if (
        not filtered_df.empty
        and "predicted_churn" in filtered_df.columns
    ):

        trend_df = filtered_df.copy()

        trend_df["Prediction Result"] = trend_df[
            "predicted_churn"
        ].map({
            True: "Churn",
            False: "No Churn",
        })

        trend_data = (
            trend_df.groupby(
                ["prediction_date", "Prediction Result"]
            )
            .size()
            .reset_index(name="Customer Count")
        )

        fig = px.line(
            trend_data,
            x="prediction_date",
            y="Customer Count",
            color="Prediction Result",
            markers=True,
            color_discrete_map={
                "Churn": "#DC2626",
                "No Churn": "#16A34A",
            },
            title="Daily Churn vs No Churn Predictions",
        )

        fig.update_layout(
            height=400,
            xaxis_title="Prediction Date",
            yaxis_title="Number of Predictions",
            legend_title="Prediction Result",
        )

        st.plotly_chart(fig, use_container_width=True)

        churn_count = int(
            trend_df["predicted_churn"].sum()
        )

        no_churn_count = len(trend_df) - churn_count

        t1, t2, t3 = st.columns(3)

        t1.metric("Filtered Predictions", f"{len(trend_df):,}")
        t2.metric("Churn Predictions", f"{churn_count:,}")
        t3.metric("No Churn Predictions", f"{no_churn_count:,}")

    else:
        st.info("Churn trend data is unavailable for this period.")

    st.caption(
        "Date-based charts use the latest 500 prediction records "
        "retrieved from the backend, not the complete prediction history."
    )

    st.divider()

    # ======================================================
    # SECTION 6: CUSTOMER RISK SEGMENTATION
    # ======================================================

    st.subheader("Customer Risk Segmentation")

    selected_risk = st.selectbox(
        "Select Risk Category",
        ["High", "Medium", "Low"],
        key="analytics_segment_risk",
    )

    with st.spinner("Loading customer segment..."):

        risk_customers, risk_error = get_risk_customers(
            risk_level=selected_risk,
            token=token,
            skip=0,
            limit=500,
        )

    if risk_error:

        st.error(risk_error)

    elif risk_customers:

        segment_df = pd.DataFrame(risk_customers)

        segment_df["churn_probability_percent"] = (
            pd.to_numeric(
                segment_df["churn_probability"],
                errors="coerce",
            ) * 100
        )

        columns = [
            "customer_id",
            "gender",
            "tenure",
            "contract",
            "internet_service",
            "monthly_charges",
            "predicted_churn",
            "churn_probability_percent",
            "predicted_at",
        ]

        available_columns = [
            col for col in columns if col in segment_df.columns
        ]

        st.caption(
            f"Showing {len(segment_df):,} "
            f"{selected_risk.lower()}-risk customers."
        )

        st.dataframe(
            segment_df[available_columns],
            use_container_width=True,
            hide_index=True,
            column_config={
                "monthly_charges": st.column_config.NumberColumn(
                    "Monthly Charges",
                    format="%.2f",
                ),
                "churn_probability_percent":
                    st.column_config.NumberColumn(
                        "Churn Probability",
                        format="%.2f%%",
                    ),
            },
        )

    elif not risk_error:
        st.info("No customers found in this risk category.")

    st.divider()

    # ======================================================
    # SECTION 7: PREDICTION RECORDS EXPLORER
    # ======================================================

    st.subheader("Prediction Records Explorer")

    if not filtered_df.empty:

        explorer_df = filtered_df.copy()

        f1, f2, f3 = st.columns(3)

        with f1:
            risk_filter = st.selectbox(
                "Filter Risk",
                ["All", "Low", "Medium", "High"],
                key="analytics_risk_filter",
            )

        with f2:
            churn_filter = st.selectbox(
                "Filter Prediction",
                ["All", "Churn", "No Churn"],
                key="analytics_churn_filter",
            )

        with f3:
            customer_search = st.text_input(
                "Search Customer ID",
                key="analytics_customer_search",
            )

        if risk_filter != "All":
            explorer_df = explorer_df[
                explorer_df["risk_level"] == risk_filter
            ]

        if churn_filter != "All":

            expected = churn_filter == "Churn"

            explorer_df = explorer_df[
                explorer_df["predicted_churn"] == expected
            ]

        if customer_search.strip():

            explorer_df = explorer_df[
                explorer_df["customer_identifier"]
                .astype(str)
                .str.contains(
                    customer_search.strip(),
                    case=False,
                    na=False,
                )
            ]

        display_columns = [
            "id",
            "customer_identifier",
            "predicted_churn",
            "churn_probability_percent",
            "risk_level",
            "model_version",
            "predicted_at",
        ]

        available_columns = [
            col for col in display_columns
            if col in explorer_df.columns
        ]

        st.caption(
            f"Showing {len(explorer_df):,} matching records."
        )

        st.dataframe(
            explorer_df[available_columns],
            use_container_width=True,
            hide_index=True,
            column_config={
                "id": "Prediction ID",
                "customer_identifier": "Customer ID",
                "predicted_churn": "Predicted Churn",
                "churn_probability_percent":
                    st.column_config.NumberColumn(
                        "Churn Probability",
                        format="%.2f%%",
                    ),
                "risk_level": "Risk Level",
                "model_version": "Model Version",
                "predicted_at": "Prediction Date",
            },
        )

        # CSV EXPORT

        csv_data = explorer_df[available_columns].to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="Download Filtered Predictions (CSV)",
            data=csv_data,
            file_name="churnguard_prediction_records.csv",
            mime="text/csv",
            use_container_width=True,
        )

    else:
        st.info("No prediction records match the selected date range.")

    # ======================================================
    # FOOTER
    # ======================================================

    st.divider()

    st.caption(
        "ChurnGuard AI | Prediction Analytics & Risk Intelligence"
    )
