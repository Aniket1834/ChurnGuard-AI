
import requests
import base64
import json

API_BASE_URL = "http://127.0.0.1:8001/api"


# ==========================================================
# AUTHENTICATION
# ==========================================================

def login_user(email: str, password: str):
    """Authenticate through the FastAPI login endpoint."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/auth/login",
            json={
                "email": email,
                "password": password
            },
            timeout=15
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code in (401, 403):
            return None, "Invalid credentials or inactive account."

        return None, f"Login failed (HTTP {response.status_code})."

    except requests.RequestException:
        return None, "Cannot connect to the backend. Check that FastAPI is running."


def get_user_role(token: str):
    """Extract the role claim from a JWT for frontend UI decisions."""
    try:
        payload_part = token.split(".")[1]
        padding = "=" * (-len(payload_part) % 4)

        decoded_payload = base64.urlsafe_b64decode(
            payload_part + padding
        )

        payload = json.loads(decoded_payload)

        return payload.get("role"), None

    except (IndexError, ValueError, TypeError, json.JSONDecodeError):
        return None, "Unable to determine user role."


# ==========================================================
# CUSTOMER MANAGEMENT
# ==========================================================

def get_customers(token: str):
    """Retrieve all active customers from FastAPI using pagination."""
    try:
        all_customers = []
        current_skip = 0
        batch_size = 100

        while True:
            response = requests.get(
                f"{API_BASE_URL}/customers/",
                headers={"Authorization": f"Bearer {token}"},
                params={
                    "skip": current_skip,
                    "limit": batch_size
                },
                timeout=60
            )

            if response.status_code == 401:
                return None, "Session expired. Please log in again."

            if response.status_code != 200:
                return None, (
                    f"Unable to retrieve customers "
                    f"(HTTP {response.status_code}): {response.text}"
                )

            batch = response.json()

            if not batch:
                break

            all_customers.extend(batch)

            if len(batch) < batch_size:
                break

            current_skip += len(batch)

        return all_customers, None

    except requests.RequestException:
        return None, "Unable to connect to the backend."


def create_customer(customer_data: dict, token: str):
    """
    Create a new customer and automatically generate
    a churn prediction through the backend.
    """
    try:
        response = requests.post(
            f"{API_BASE_URL}/customers/",
            json=customer_data,
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=60
        )

        if response.status_code == 201:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        if response.status_code == 403:
            return None, "You do not have permission to add customers."

        if response.status_code == 409:
            return None, "This Customer ID already exists."

        if response.status_code == 422:
            return None, f"Invalid customer data: {response.text}"

        return None, (
            f"Unable to create customer (HTTP {response.status_code}): "
            f"{response.text}"
        )

    except requests.RequestException:
        return None, "Unable to connect to the backend."


def get_customer_by_id(customer_id: int, token: str):
    """Retrieve one customer using the database ID."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/customers/{customer_id}",
            headers={"Authorization": f"Bearer {token}"},
            timeout=30
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        if response.status_code == 404:
            return None, "Customer not found."

        return None, f"Unable to retrieve customer (HTTP {response.status_code})."

    except requests.RequestException:
        return None, "Unable to connect to the backend."


def update_customer(customer_id: int, customer_data: dict, token: str):
    """Update a customer using the complete customer payload."""
    try:
        response = requests.put(
            f"{API_BASE_URL}/customers/{customer_id}",
            json=customer_data,
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=30
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        if response.status_code == 403:
            return None, "You do not have permission to update customers."

        if response.status_code == 404:
            return None, "Customer not found."

        if response.status_code == 422:
            return None, f"Invalid customer data: {response.text}"

        return None, f"Unable to update customer (HTTP {response.status_code})."

    except requests.RequestException:
        return None, "Unable to connect to the backend."


# ==========================================================
# CUSTOMER PREDICTION
# ==========================================================

def get_customer_prediction(customer_id: str, token: str):
    """Retrieve the latest prediction using external customer ID."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/predictions/customer/{customer_id}",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=30
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        if response.status_code == 404:
            return None, "No prediction found for this customer."

        return None, (
            f"Unable to retrieve prediction "
            f"(HTTP {response.status_code})."
        )

    except requests.RequestException:
        return None, "Unable to connect to the backend."


def generate_customer_prediction(customer_id: str, token: str):
    """Generate and store a fresh churn prediction for a customer."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/predictions/customer/{customer_id}/predict",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=60
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        if response.status_code == 403:
            return None, "You do not have permission to generate predictions."

        if response.status_code == 404:
            return None, "Customer not found."

        return None, (
            f"Unable to generate prediction (HTTP {response.status_code}): "
            f"{response.text}"
        )

    except requests.RequestException:
        return None, "Unable to connect to the backend."


def get_customer_prediction_history(customer_id: str, token: str):
    """Retrieve prediction history using external customer ID."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/predictions/customer/{customer_id}/history",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=30
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        if response.status_code == 404:
            return None, "Prediction history not found."

        return None, (
            f"Unable to retrieve prediction history "
            f"(HTTP {response.status_code})."
        )

    except requests.RequestException:
        return None, "Unable to connect to the backend."


# ==========================================================
# CUSTOMER EXPLAINABILITY
# ==========================================================

def get_customer_explanation(customer_id: str, token: str):
    """Retrieve SHAP explanation for a customer."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/predictions/customer/{customer_id}/explanation",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=60
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        if response.status_code == 404:
            return None, "Customer not found."

        return None, f"Request failed (HTTP {response.status_code})."

    except requests.RequestException:
        return None, "Unable to connect to the backend."


# ==========================================================
# PREDICTION ANALYTICS
# ==========================================================

def get_prediction_summary(token: str):
    """Retrieve churn prediction statistics."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/predictions/summary",
            headers={
                "Authorization": f"Bearer {token}"
            },
            timeout=30
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        return None, (
            f"Unable to retrieve prediction summary "
            f"(HTTP {response.status_code})."
        )

    except requests.RequestException:
        return None, "Unable to connect to the backend."


# ==========================================================
# PREDICTION ANALYTICS APIs
# ==========================================================

def get_all_predictions(
    token: str,
    risk_level: str = None,
    predicted_churn: bool = None,
    skip: int = 0,
    limit: int = 500
):
    """Retrieve all prediction records using pagination."""
    try:
        all_predictions = []
        current_skip = skip
        batch_size = min(limit, 500)

        while True:
            params = {
                "skip": current_skip,
                "limit": batch_size
            }

            if risk_level:
                params["risk_level"] = risk_level

            if predicted_churn is not None:
                params["predicted_churn"] = predicted_churn

            response = requests.get(
                f"{API_BASE_URL}/predictions/",
                headers={
                    "Authorization": f"Bearer {token}"
                },
                params=params,
                timeout=60
            )

            if response.status_code == 401:
                return None, "Session expired. Please log in again."

            if response.status_code == 400:
                return None, f"Invalid prediction filter: {response.text}"

            if response.status_code != 200:
                return None, (
                    f"Unable to retrieve predictions "
                    f"(HTTP {response.status_code})."
                )

            batch = response.json()

            if not batch:
                break

            all_predictions.extend(batch)

            if len(batch) < batch_size:
                break

            current_skip += len(batch)

        return all_predictions, None

    except requests.RequestException:
        return None, "Unable to connect to the backend."


def get_risk_dashboard(token: str):
    """Retrieve latest customer risk distribution."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/predictions/risk-dashboard",
            headers={"Authorization": f"Bearer {token}"},
            timeout=30
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        return None, (
            f"Unable to retrieve risk dashboard "
            f"(HTTP {response.status_code})."
        )

    except requests.RequestException:
        return None, "Unable to connect to the backend."


def get_risk_customers(
    risk_level: str,
    token: str,
    skip: int = 0,
    limit: int = 500
):
    """Retrieve customers belonging to a specific risk category."""
    try:
        response = requests.get(
            f"{API_BASE_URL}/predictions/risk-customers",
            headers={"Authorization": f"Bearer {token}"},
            params={
                "risk_level": risk_level,
                "skip": skip,
                "limit": limit
            },
            timeout=60
        )

        if response.status_code == 200:
            return response.json(), None

        if response.status_code == 401:
            return None, "Session expired. Please log in again."

        if response.status_code == 422:
            return None, f"Invalid risk category: {response.text}"

        return None, (
            f"Unable to retrieve risk customers "
            f"(HTTP {response.status_code})."
        )

    except requests.RequestException:
        return None, "Unable to connect to the backend."
