
import streamlit as st
import pandas as pd
import plotly.express as px

from frontend.components.api_client import (
    get_customer_explanation
)


def render_explainability():

    token = st.session_state.access_token

    st.header("Explainable AI Dashboard")

    st.write(
        "Understand the factors influencing individual "
        "customer churn predictions using SHAP."
    )

    customer_id = st.text_input(
        "Customer ID",
        placeholder="Example: 7590-VHVEG"
    )

    if st.button(
        "Generate SHAP Explanation",
        type="primary"
    ):

        if not customer_id.strip():

            st.warning("Enter a valid customer ID.")

        else:

            with st.spinner("Generating SHAP explanation..."):

                result, error = get_customer_explanation(
                    customer_id.strip(),
                    token
                )

            if error:

                if "Session expired" in error:
                    st.session_state.access_token = None
                    st.session_state.user_email = None
                    st.session_state.pop("shap_result", None)
                    st.rerun()

                st.error(error)

            else:

                st.session_state.shap_result = result

    if "shap_result" not in st.session_state:
        return

    result = st.session_state.shap_result

    st.divider()

    st.subheader("Customer Prediction")

    col1, col2 = st.columns(2)

    probability = result["churn_probability"]

    with col1:
        st.metric(
            "Churn Probability",
            f"{probability * 100:.2f}%"
        )

    with col2:
        st.metric(
            "Model Version",
            result["model_version"]
        )

    st.progress(
        max(0.0, min(1.0, probability))
    )

    st.caption(
        f"Customer ID: {result['customer_id']}"
    )

    st.divider()

    st.subheader("Top 10 Churn Influencing Factors")

    factors = result["top_factors"]

    if not factors:
        st.warning("No SHAP factors were returned.")
        return

    df = pd.DataFrame(factors)

    df["feature"] = (
        df["feature"]
        .str.replace("num__", "", regex=False)
        .str.replace("cat__", "", regex=False)
    )

    df["impact_direction"] = df["impact"]

    fig = px.bar(
        df.sort_values(
            "shap_value",
            ascending=True
        ),
        x="shap_value",
        y="feature",
        color="impact_direction",
        orientation="h",
        color_discrete_map={
            "Increases churn risk": "#E74C3C",
            "Decreases churn risk": "#2ECC71"
        },
        labels={
            "shap_value": "SHAP Value",
            "feature": "Feature",
            "impact_direction": "Impact"
        },
        title="SHAP Feature Contributions"
    )

    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color="gray"
    )

    fig.update_layout(
        height=550,
        yaxis_title="",
        xaxis_title="SHAP Value",
        legend_title="Impact Direction"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.subheader("Feature Impact Details")

    display_df = df[
        ["feature", "shap_value", "impact"]
    ].copy()

    display_df["shap_value"] = (
        display_df["shap_value"].round(4)
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.info(
        "Positive SHAP values increase model output toward "
        "churn; negative values decrease it. SHAP values are "
        "model-output contributions, not percentage-point "
        "changes in churn probability."
    )
