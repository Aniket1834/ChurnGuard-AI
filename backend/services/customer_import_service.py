
from io import BytesIO
from decimal import Decimal, InvalidOperation

import pandas as pd

from backend.models.customer import Customer


# ==========================================================
# COLUMN MAPPING
# Supports original Telco dataset and application field names
# ==========================================================

COLUMN_MAPPING = {
    "customerID": "customer_id",
    "customer_id": "customer_id",
    "gender": "gender",
    "SeniorCitizen": "senior_citizen",
    "senior_citizen": "senior_citizen",
    "Partner": "partner",
    "partner": "partner",
    "Dependents": "dependents",
    "dependents": "dependents",
    "tenure": "tenure",
    "PhoneService": "phone_service",
    "phone_service": "phone_service",
    "MultipleLines": "multiple_lines",
    "multiple_lines": "multiple_lines",
    "InternetService": "internet_service",
    "internet_service": "internet_service",
    "OnlineSecurity": "online_security",
    "online_security": "online_security",
    "OnlineBackup": "online_backup",
    "online_backup": "online_backup",
    "DeviceProtection": "device_protection",
    "device_protection": "device_protection",
    "TechSupport": "tech_support",
    "tech_support": "tech_support",
    "StreamingTV": "streaming_tv",
    "streaming_tv": "streaming_tv",
    "StreamingMovies": "streaming_movies",
    "streaming_movies": "streaming_movies",
    "Contract": "contract",
    "contract": "contract",
    "PaperlessBilling": "paperless_billing",
    "paperless_billing": "paperless_billing",
    "PaymentMethod": "payment_method",
    "payment_method": "payment_method",
    "MonthlyCharges": "monthly_charges",
    "monthly_charges": "monthly_charges",
    "TotalCharges": "total_charges",
    "total_charges": "total_charges",
}


# ==========================================================
# FIELD DEFINITIONS
# ==========================================================

REQUIRED_COLUMNS = {"customer_id"}

BOOLEAN_FIELDS = {
    "senior_citizen",
    "partner",
    "dependents",
    "phone_service",
    "paperless_billing",
}

DECIMAL_FIELDS = {
    "monthly_charges",
    "total_charges",
}

STRING_FIELDS = {
    "gender",
    "multiple_lines",
    "internet_service",
    "online_security",
    "online_backup",
    "device_protection",
    "tech_support",
    "streaming_tv",
    "streaming_movies",
    "contract",
    "payment_method",
}


# ==========================================================
# READ CSV OR EXCEL FILE
# ==========================================================

def read_import_file(filename: str, file_content: bytes):
    """Read CSV or XLSX content into a pandas DataFrame."""

    extension = filename.lower().rsplit(".", 1)[-1]

    try:
        if extension == "csv":
            dataframe = pd.read_csv(
                BytesIO(file_content),
                dtype=str
            )

        elif extension == "xlsx":
            dataframe = pd.read_excel(
                BytesIO(file_content),
                dtype=str,
                engine="openpyxl"
            )

        else:
            raise ValueError(
                "Only CSV and XLSX files are supported."
            )

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError(
            f"Unable to read uploaded file: {str(exc)}"
        )

    if dataframe.empty:
        raise ValueError(
            "Uploaded file contains no customer records."
        )

    dataframe.columns = [
        str(column).strip()
        for column in dataframe.columns
    ]

    return dataframe


# ==========================================================
# NORMALIZE COLUMN NAMES
# ==========================================================

def normalize_columns(dataframe: pd.DataFrame):
    """Map source columns to application database field names."""

    normalized = {}

    for column in dataframe.columns:

        mapped_name = COLUMN_MAPPING.get(column.strip())

        if mapped_name:

            if mapped_name in normalized:
                raise ValueError(
                    f"Duplicate column mapping detected: {mapped_name}"
                )

            normalized[mapped_name] = column

    if not REQUIRED_COLUMNS.issubset(normalized.keys()):
        raise ValueError(
            "Missing required column: customerID or customer_id."
        )

    result = pd.DataFrame(index=dataframe.index)

    for target_column, source_column in normalized.items():
        result[target_column] = dataframe[source_column]

    return result


# ==========================================================
# BOOLEAN CONVERSION
# ==========================================================

def parse_boolean(value, field_name: str):
    """Convert Yes/No, True/False and 1/0 into booleans."""

    if pd.isna(value) or str(value).strip() == "":
        return None

    normalized = str(value).strip().lower()

    if normalized in {"yes", "true", "1"}:
        return True

    if normalized in {"no", "false", "0"}:
        return False

    raise ValueError(
        f"{field_name} must contain Yes/No, True/False or 1/0."
    )


# ==========================================================
# DECIMAL CONVERSION
# ==========================================================

def parse_decimal(value, field_name: str):
    """Convert a value into a non-negative Decimal."""

    if pd.isna(value) or str(value).strip() == "":
        return None

    try:
        number = Decimal(str(value).strip())

        if not number.is_finite() or number < 0:
            raise ValueError

        return number

    except (InvalidOperation, ValueError):
        raise ValueError(
            f"{field_name} must be a valid non-negative number."
        )


# ==========================================================
# CUSTOMER ROW VALIDATION
# ==========================================================

def parse_customer_row(row):
    """Validate and convert one row into customer data."""

    customer = {}

    for field, value in row.items():

        # Customer ID
        if field == "customer_id":

            if pd.isna(value) or not str(value).strip():
                raise ValueError("Customer ID is required.")

            customer[field] = str(value).strip()

        # Boolean fields
        elif field in BOOLEAN_FIELDS:

            parsed = parse_boolean(value, field)

            if parsed is not None:
                customer[field] = parsed

        # Decimal fields
        elif field in DECIMAL_FIELDS:

            parsed = parse_decimal(value, field)

            if parsed is not None:
                customer[field] = parsed

        # Tenure
        elif field == "tenure":

            if pd.isna(value) or str(value).strip() == "":
                customer[field] = 0

            else:
                try:
                    decimal_value = Decimal(str(value).strip())

                    if (
                        not decimal_value.is_finite()
                        or decimal_value < 0
                        or decimal_value != decimal_value.to_integral_value()
                    ):
                        raise ValueError

                    customer[field] = int(decimal_value)

                except (InvalidOperation, ValueError):
                    raise ValueError(
                        "tenure must be a non-negative integer."
                    )

        # String fields
        elif field in STRING_FIELDS:

            if pd.isna(value) or str(value).strip() == "":
                customer[field] = None

            else:
                customer[field] = str(value).strip()

    return customer


# ==========================================================
# VALIDATE COMPLETE DATAFRAME
# ==========================================================

def validate_import_dataframe(dataframe: pd.DataFrame):
    """
    Validate every uploaded row.

    Returns:
        valid_records
        invalid_records
        duplicate_ids
    """

    normalized = normalize_columns(dataframe)

    valid_records = []
    invalid_records = []

    seen_ids = set()
    duplicate_ids = set()

    for index, row in normalized.iterrows():

        row_number = index + 2

        try:
            customer = parse_customer_row(row)

            customer_id = customer["customer_id"]

            if customer_id in seen_ids:

                duplicate_ids.add(customer_id)

                raise ValueError(
                    "Duplicate customer ID within uploaded file."
                )

            seen_ids.add(customer_id)

            valid_records.append(customer)

        except Exception as exc:

            raw_customer_id = row.get("customer_id", "")

            invalid_records.append({
                "row": row_number,
                "customer_id": (
                    str(raw_customer_id)
                    if not pd.isna(raw_customer_id)
                    else ""
                ),
                "error": str(exc),
            })

    return (
        valid_records,
        invalid_records,
        sorted(duplicate_ids)
    )


# ==========================================================
# DATABASE DUPLICATE DETECTION
# ==========================================================

def filter_existing_customers(valid_records, db):
    """
    Separate new customer records from IDs already in database.

    Checks active and inactive customers because customer_id
    is unique across the entire customers table.
    """

    if not valid_records:
        return [], []

    customer_ids = [
        record["customer_id"]
        for record in valid_records
    ]

    existing_ids = {
        customer_id
        for (customer_id,) in (
            db.query(Customer.customer_id)
            .filter(
                Customer.customer_id.in_(customer_ids)
            )
            .all()
        )
    }

    new_records = []
    duplicate_records = []

    for record in valid_records:

        if record["customer_id"] in existing_ids:

            duplicate_records.append({
                "customer_id": record["customer_id"],
                "error": "Customer ID already exists in database."
            })

        else:
            new_records.append(record)

    return new_records, duplicate_records
