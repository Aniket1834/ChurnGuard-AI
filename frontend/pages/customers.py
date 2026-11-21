
import pandas as pd
import plotly.express as px
import streamlit as st

from frontend.components.api_client import (
    get_customers,
    get_customer_by_id,
    get_customer_prediction,
    generate_customer_prediction,
    get_customer_prediction_history,
    get_customer_explanation,
    update_customer,
)


def _handle_session_error(error):
    """Clear the local session when the API reports an expired token."""

    if error and "Session expired" in error:
        st.session_state.access_token = None
        st.session_state.user_email = None
        st.session_state.user_role = None
        st.session_state.pop("shap_result", None)
        st.session_state.pop("customer_shap_result", None)
        st.rerun()


def _display_value(value):
    """Format missing and boolean values for profile display."""

    if value is None:
        return "Not available"

    if isinstance(value, bool):
        return "Yes" if value else "No"

    return str(value)


def _render_profile(customer):
    """Display customer demographics, subscription and billing details."""

    st.subheader("Customer Profile")

    st.markdown("**Customer Information**")

    col1, col2, col3 = st.columns(3)

    col1.metric("Database ID", customer.get("id", "N/A"))
    col2.metric("Customer ID", customer.get("customer_id", "N/A"))

    col3.metric(
        "Account Status",
        "Active" if customer.get("is_active") else "Inactive",
    )

    sections = {
        "Demographics": {
            "Gender": customer.get("gender"),
            "Senior Citizen": customer.get("senior_citizen"),
            "Partner": customer.get("partner"),
            "Dependents": customer.get("dependents"),
        },
        "Subscription & Services": {
            "Tenure (Months)": customer.get("tenure"),
            "Phone Service": customer.get("phone_service"),
            "Multiple Lines": customer.get("multiple_lines"),
            "Internet Service": customer.get("internet_service"),
            "Online Security": customer.get("online_security"),
            "Online Backup": customer.get("online_backup"),
            "Device Protection": customer.get("device_protection"),
            "Tech Support": customer.get("tech_support"),
            "Streaming TV": customer.get("streaming_tv"),
            "Streaming Movies": customer.get("streaming_movies"),
        },
        "Contract & Billing": {
            "Contract": customer.get("contract"),
            "Paperless Billing": customer.get("paperless_billing"),
            "Payment Method": customer.get("payment_method"),
            "Monthly Charges": customer.get("monthly_charges"),
            "Total Charges": customer.get("total_charges"),
        },
    }

    for section, values in sections.items():

        st.markdown(f"**{section}**")

        df = pd.DataFrame([
            {
                "Attribute": key,
                "Value": _display_value(value),
            }
            for key, value in values.items()
        ])

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
        )


def _render_edit_form(customer, token, role):
    """Render the role-restricted customer edit form."""

    st.divider()
    st.subheader("Edit Customer Details")

    if role not in ("admin", "retention_manager"):

        st.info(
            "Your Data Scientist role has read-only access "
            "to customer records."
        )

        return

    st.caption(
        "Update customer demographics, subscription, contract "
        "and billing information."
    )

    def get_options(current, choices):
        """Preserve None and unexpected existing values in dropdowns."""

        options = [None] + list(choices)

        if current is not None and current not in options:
            options.insert(1, current)

        return options

    def format_option(value):
        """Display None as Not available."""

        return "Not available" if value is None else value

    with st.form(
        key=f"edit_customer_{customer['id']}",
        clear_on_submit=False,
    ):

        st.markdown("**Customer Information**")

        customer_id = st.text_input(
            "External Customer ID",
            value=customer.get("customer_id") or "",
            max_chars=50,
        )

        st.markdown("**Demographics**")

        col1, col2 = st.columns(2)

        with col1:

            gender_options = get_options(
                customer.get("gender"),
                ["Female", "Male"],
            )

            gender = st.selectbox(
                "Gender",
                options=gender_options,
                index=gender_options.index(
                    customer.get("gender")
                ),
                format_func=format_option,
            )

            senior_citizen = st.checkbox(
                "Senior Citizen",
                value=bool(customer.get("senior_citizen")),
            )

        with col2:

            partner = st.checkbox(
                "Has Partner",
                value=bool(customer.get("partner")),
            )

            dependents = st.checkbox(
                "Has Dependents",
                value=bool(customer.get("dependents")),
            )

        st.markdown("**Subscription & Services**")

        tenure = st.number_input(
            "Tenure (Months)",
            min_value=0,
            max_value=1000,
            value=int(customer.get("tenure") or 0),
            step=1,
        )

        phone_service = st.selectbox(
            "Phone Service",
            options=[True, False, None],
            format_func=lambda x: {
                True: "Yes",
                False: "No",
                None: "Not available",
            }[x],
            index={
                True: 0,
                False: 1,
                None: 2,
            }.get(customer.get("phone_service"), 2),
        )

        categorical_fields = {
            "Multiple Lines": (
                "multiple_lines",
                ["Yes", "No", "No phone service"],
            ),
            "Internet Service": (
                "internet_service",
                ["DSL", "Fiber optic", "No"],
            ),
            "Online Security": (
                "online_security",
                ["Yes", "No", "No internet service"],
            ),
            "Online Backup": (
                "online_backup",
                ["Yes", "No", "No internet service"],
            ),
            "Device Protection": (
                "device_protection",
                ["Yes", "No", "No internet service"],
            ),
            "Tech Support": (
                "tech_support",
                ["Yes", "No", "No internet service"],
            ),
            "Streaming TV": (
                "streaming_tv",
                ["Yes", "No", "No internet service"],
            ),
            "Streaming Movies": (
                "streaming_movies",
                ["Yes", "No", "No internet service"],
            ),
        }

        categorical_values = {}

        for label, (field, choices) in categorical_fields.items():

            current = customer.get(field)

            options = get_options(
                current,
                choices,
            )

            categorical_values[field] = st.selectbox(
                label,
                options=options,
                index=options.index(current),
                format_func=format_option,
            )

        st.markdown("**Contract & Billing**")

        contract_options = get_options(
            customer.get("contract"),
            [
                "Month-to-month",
                "One year",
                "Two year",
            ],
        )

        contract = st.selectbox(
            "Contract",
            options=contract_options,
            index=contract_options.index(
                customer.get("contract")
            ),
            format_func=format_option,
        )

        paperless_billing = st.selectbox(
            "Paperless Billing",
            options=[True, False, None],
            format_func=lambda x: {
                True: "Yes",
                False: "No",
                None: "Not available",
            }[x],
            index={
                True: 0,
                False: 1,
                None: 2,
            }.get(customer.get("paperless_billing"), 2),
        )

        payment_options = get_options(
            customer.get("payment_method"),
            [
                "Electronic check",
                "Mailed check",
                "Bank transfer (automatic)",
                "Credit card (automatic)",
            ],
        )

        payment_method = st.selectbox(
            "Payment Method",
            options=payment_options,
            index=payment_options.index(
                customer.get("payment_method")
            ),
            format_func=format_option,
        )

        col1, col2 = st.columns(2)

        with col1:

            monthly_charges = st.number_input(
                "Monthly Charges",
                min_value=0.0,
                value=float(
                    customer.get("monthly_charges") or 0
                ),
                step=0.01,
                format="%.2f",
            )

        with col2:

            total_charges = st.number_input(
                "Total Charges",
                min_value=0.0,
                value=float(
                    customer.get("total_charges") or 0
                ),
                step=0.01,
                format="%.2f",
            )

        submitted = st.form_submit_button(
            "Save Customer Changes",
            type="primary",
            use_container_width=True,
        )

    if submitted:

        if not customer_id.strip():

            st.error("Customer ID cannot be empty.")
            return

        customer_data = {
            "customer_id": customer_id.strip(),
            "gender": gender,
            "senior_citizen": senior_citizen,
            "partner": partner,
            "dependents": dependents,
            "tenure": int(tenure),
            "phone_service": phone_service,
            "multiple_lines": categorical_values["multiple_lines"],
            "internet_service": categorical_values["internet_service"],
            "online_security": categorical_values["online_security"],
            "online_backup": categorical_values["online_backup"],
            "device_protection": categorical_values["device_protection"],
            "tech_support": categorical_values["tech_support"],
            "streaming_tv": categorical_values["streaming_tv"],
            "streaming_movies": categorical_values["streaming_movies"],
            "contract": contract,
            "paperless_billing": paperless_billing,
            "payment_method": payment_method,
            "monthly_charges": monthly_charges,
            "total_charges": total_charges,
        }

        with st.spinner("Updating customer record..."):

            updated_customer, error = update_customer(
                int(customer["id"]),
                customer_data,
                token,
            )

        if error:

            _handle_session_error(error)
            st.error(error)

        else:

            st.session_state.pop(
                "customer_shap_result",
                None,
            )

            st.session_state.pop(
                "customer_shap_customer_id",
                None,
            )

            st.session_state.pop(
                "selected_customer_label",
                None,
            )

            st.session_state["customer_updated"] = True

            st.rerun()


def _render_generate_prediction(customer_id, token):
    """Generate and store a fresh prediction for the selected customer."""

    st.subheader("Generate New Prediction")

    st.caption(
        "Evaluate the latest saved customer information using "
        "the trained churn prediction model."
    )

    if st.button(
        "Generate New Prediction",
        type="primary",
        key=f"generate_prediction_{customer_id}",
        use_container_width=True,
    ):

        with st.spinner(
            "Generating a fresh churn prediction..."
        ):

            result, error = generate_customer_prediction(
                customer_id,
                token,
            )

        if error:

            _handle_session_error(error)
            st.error(error)

        else:

            st.session_state[
                "customer_prediction_generated_for"
            ] = customer_id

            st.session_state.pop(
                "customer_shap_result",
                None,
            )

            st.session_state.pop(
                "customer_shap_customer_id",
                None,
            )

            st.rerun()

    generated_for = st.session_state.get(
        "customer_prediction_generated_for"
    )

    if generated_for == customer_id:

        st.success(
            "New churn prediction generated and saved successfully."
        )

        st.session_state.pop(
            "customer_prediction_generated_for",
            None,
        )

    if st.session_state.pop("customer_updated", False):

        st.success(
            "Customer details updated successfully."
        )

        st.warning(
            "The previous prediction may still reflect the earlier "
            "customer information. Generate a new prediction to "
            "evaluate the updated details."
        )


def _render_prediction(prediction):
    """Display the latest churn prediction."""

    st.subheader("Churn Intelligence")

    if not prediction:

        st.info(
            "No prediction is available for this customer."
        )

        return

    probability = float(
        prediction.get("churn_probability", 0)
    )

    risk_level = prediction.get(
        "risk_level",
        "Unknown",
    )

    predicted_churn = prediction.get(
        "predicted_churn",
        False,
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Churn Probability",
        f"{probability * 100:.2f}%",
    )

    col2.metric(
        "Risk Level",
        risk_level,
    )

    col3.metric(
        "Prediction",
        "Churn" if predicted_churn else "No Churn",
    )

    st.progress(
        max(0.0, min(1.0, probability))
    )

    st.caption(
        f"Model: {prediction.get('model_version', 'N/A')}"
    )

    st.caption(
        f"Predicted at: {prediction.get('predicted_at', 'N/A')}"
    )


def _render_prediction_history(history):
    """Display historical churn predictions."""

    st.subheader("Prediction History")

    if not history:

        st.info(
            "No prediction history is available."
        )

        return

    history_df = pd.DataFrame(history)

    display_columns = [
        "id",
        "predicted_churn",
        "churn_probability",
        "risk_level",
        "model_version",
        "predicted_at",
    ]

    available_columns = [
        column
        for column in display_columns
        if column in history_df.columns
    ]

    if "predicted_churn" in history_df.columns:

        history_df["predicted_churn"] = (
            history_df["predicted_churn"]
            .map({
                True: "Churn",
                False: "No Churn",
            })
        )

    if "churn_probability" in history_df.columns:

        history_df["churn_probability"] = (
            history_df["churn_probability"]
            .apply(
                lambda value: (
                    f"{float(value) * 100:.2f}%"
                )
            )
        )

    st.dataframe(
        history_df[available_columns],
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        f"{len(history_df)} historical prediction record(s) returned."
    )


def _render_shap_explanation(customer_id, token):
    """Generate and display SHAP-based churn explanations."""

    st.subheader("Explainable AI")

    if st.button(
        "Generate SHAP Explanation",
        type="primary",
        key="customer_shap_button",
    ):

        with st.spinner("Generating SHAP explanation..."):

            result, error = get_customer_explanation(
                customer_id,
                token,
            )

        if error:

            _handle_session_error(error)
            st.error(error)

        else:

            st.session_state.customer_shap_result = result

            st.session_state.customer_shap_customer_id = (
                customer_id
            )

    result = st.session_state.get(
        "customer_shap_result"
    )

    stored_customer_id = st.session_state.get(
        "customer_shap_customer_id"
    )

    if not result or stored_customer_id != customer_id:

        st.caption(
            "Generate an explanation to understand the factors "
            "influencing this customer's churn prediction."
        )

        return

    factors = result.get(
        "top_factors",
        [],
    )

    if not factors:

        st.warning(
            "No SHAP factors were returned."
        )

        return

    probability = result.get(
        "churn_probability",
        0,
    )

    st.metric(
        "Explanation Churn Probability",
        f"{probability * 100:.2f}%",
    )

    st.caption(
        f"Model Version: {result.get('model_version', 'N/A')}"
    )

    df = pd.DataFrame(factors)

    if not {
        "feature",
        "shap_value",
        "impact",
    }.issubset(df.columns):

        st.warning(
            "The SHAP response has an unexpected structure."
        )

        return

    df["feature"] = (
        df["feature"]
        .astype(str)
        .str.replace("num__", "", regex=False)
        .str.replace("cat__", "", regex=False)
    )

    fig = px.bar(
        df.sort_values(
            "shap_value",
            ascending=True,
        ),
        x="shap_value",
        y="feature",
        color="impact",
        orientation="h",
        color_discrete_map={
            "Increases churn risk": "#E74C3C",
            "Decreases churn risk": "#2ECC71",
        },
        labels={
            "shap_value": "SHAP Value",
            "feature": "Feature",
            "impact": "Impact Direction",
        },
        title="Customer Churn Influencing Factors",
    )

    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color="gray",
    )

    fig.update_layout(
        height=500,
        yaxis_title="",
        xaxis_title="SHAP Value",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    display_df = df[
        [
            "feature",
            "shap_value",
            "impact",
        ]
    ].copy()

    display_df["shap_value"] = (
        display_df["shap_value"].round(4)
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

    st.info(
        "Positive SHAP values increase model output toward churn; "
        "negative values decrease it. SHAP values are model-output "
        "contributions, not percentage-point changes in probability."
    )


def render_customers():
    """Render the complete Customer Management page."""

    token = st.session_state.access_token

    role = st.session_state.get(
        "user_role"
    )

    st.title("Customer Management")

    st.caption(
        "Customer profiles, churn predictions, risk intelligence "
        "and prediction history."
    )

    if st.button(
        "Refresh Customer Data",
        key="refresh_customer_data",
    ):

        st.rerun()

    with st.spinner("Loading customer directory..."):

        customers, error = get_customers(token)

    if error:

        _handle_session_error(error)
        st.error(error)

        return

    if not customers:

        st.warning(
            "No customer records are available."
        )

        return

    customer_df = pd.DataFrame(customers)

    st.divider()

    st.subheader("Customer Directory")

    search = st.text_input(
        "Search by Customer ID",
        placeholder="Enter external customer ID...",
        key="customer_directory_search",
    )

    filtered_customers = customer_df.copy()

    if search.strip():

        filtered_customers = filtered_customers[
            filtered_customers["customer_id"]
            .astype(str)
            .str.contains(
                search.strip(),
                case=False,
                na=False,
            )
        ]

    st.caption(
        f"Showing {len(filtered_customers)} matching records "
        f"from {len(customer_df)} API-returned customers."
    )

    directory_columns = [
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
        for column in directory_columns
        if column in filtered_customers.columns
    ]

    st.dataframe(
        filtered_customers[available_columns],
        use_container_width=True,
        hide_index=True,
    )

    if filtered_customers.empty:

        st.info(
            "No customers match your search."
        )

        return

    customer_options = {}

    for customer_record in filtered_customers.to_dict("records"):

        label = (
            f"{customer_record.get('customer_id')} "
            f"(Database ID: {customer_record.get('id')})"
        )

        customer_options[label] = customer_record

    selected_label = st.selectbox(
        "Select Customer",
        options=list(customer_options.keys()),
        key="selected_customer_label",
    )

    selected_customer = customer_options[selected_label]

    database_id = int(
        selected_customer["id"]
    )

    external_id = str(
        selected_customer["customer_id"]
    )

    st.divider()

    with st.spinner("Loading customer intelligence..."):

        customer, customer_error = get_customer_by_id(
            database_id,
            token,
        )

        prediction, prediction_error = get_customer_prediction(
            external_id,
            token,
        )

        history, history_error = get_customer_prediction_history(
            external_id,
            token,
        )

    if customer_error:

        _handle_session_error(customer_error)
        st.error(customer_error)

        return

    if customer is None:

        st.warning(
            "Customer profile could not be loaded."
        )

        return

    _render_profile(customer)

    _render_edit_form(
        customer,
        token,
        role,
    )

    st.divider()

    _render_generate_prediction(
        external_id,
        token,
    )

    st.divider()

    if prediction_error:

        _handle_session_error(prediction_error)
        st.warning(prediction_error)

    _render_prediction(prediction)

    st.divider()

    if history_error:

        _handle_session_error(history_error)
        st.warning(history_error)

    _render_prediction_history(history)

    st.divider()

    _render_shap_explanation(
        external_id,
        token,
    )

    st.divider()

    st.caption(
        "ChurnGuard AI | Customer Churn Intelligence Platform"
    )
