
import pandas as pd

from decimal import Decimal
from sqlalchemy.exc import SQLAlchemyError

from backend.database.dependencies import SessionLocal
from backend.models.customer import Customer


DATASET_PATH = "data/processed/telco_customer_churn_clean.csv"


def yes_no_to_bool(value):
    """Convert Yes/No values into Python Boolean values."""

    if pd.isna(value):
        return None

    value = str(value).strip().lower()

    if value == "yes":
        return True

    if value == "no":
        return False

    raise ValueError(f"Unexpected Yes/No value: {value}")


def convert_charge(value):
    """Convert charge values into Decimal."""

    if pd.isna(value):
        return None

    return Decimal(str(value))


def import_customers():

    print("Starting ChurnGuard AI customer import...")

    # Read the cleaned dataset.
    df = pd.read_csv(DATASET_PATH)

    print(f"Dataset records found: {len(df)}")

    # Check required dataset columns.
    required_columns = [
        "customerID",
        "gender",
        "SeniorCitizen",
        "Partner",
        "Dependents",
        "tenure",
        "PhoneService",
        "MultipleLines",
        "InternetService",
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "TechSupport",
        "StreamingTV",
        "StreamingMovies",
        "Contract",
        "PaperlessBilling",
        "PaymentMethod",
        "MonthlyCharges",
        "TotalCharges",
        "Churn",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing dataset columns: {missing_columns}"
        )

    # Check duplicate customer IDs in the CSV.
    if df["customerID"].duplicated().any():
        raise ValueError(
            "Duplicate customer IDs found in the dataset."
        )

    db = SessionLocal()

    inserted_count = 0
    skipped_count = 0

    try:

        # Retrieve existing customer IDs to prevent duplicates.
        existing_ids = {
            row[0]
            for row in db.query(Customer.customer_id).all()
        }

        print(
            f"Existing customers in database: {len(existing_ids)}"
        )

        customers_to_insert = []

        for _, row in df.iterrows():

            customer_id = str(row["customerID"]).strip()

            # Skip customers that already exist.
            if customer_id in existing_ids:
                skipped_count += 1
                continue

            customer = Customer(

                customer_id=customer_id,

                gender=row["gender"],

                senior_citizen=bool(int(row["SeniorCitizen"])),

                partner=yes_no_to_bool(row["Partner"]),

                dependents=yes_no_to_bool(row["Dependents"]),

                tenure=int(row["tenure"]),

                phone_service=yes_no_to_bool(row["PhoneService"]),

                multiple_lines=row["MultipleLines"],

                internet_service=row["InternetService"],

                online_security=row["OnlineSecurity"],

                online_backup=row["OnlineBackup"],

                device_protection=row["DeviceProtection"],

                tech_support=row["TechSupport"],

                streaming_tv=row["StreamingTV"],

                streaming_movies=row["StreamingMovies"],

                contract=row["Contract"],

                paperless_billing=yes_no_to_bool(
                    row["PaperlessBilling"]
                ),

                payment_method=row["PaymentMethod"],

                monthly_charges=convert_charge(
                    row["MonthlyCharges"]
                ),

                total_charges=convert_charge(
                    row["TotalCharges"]
                ),

                churn=yes_no_to_bool(row["Churn"]),

                is_active=True,
            )

            customers_to_insert.append(customer)

            # Add the ID to prevent duplicates within this run.
            existing_ids.add(customer_id)

        # Insert in batches.
        batch_size = 500

        for start in range(0, len(customers_to_insert), batch_size):

            batch = customers_to_insert[
                start:start + batch_size
            ]

            db.add_all(batch)
            db.flush()

            inserted_count += len(batch)

            print(
                f"Inserted {inserted_count} customers..."
            )

        db.commit()

        print("\nCustomer import completed successfully!")
        print(f"Total dataset records: {len(df)}")
        print(f"New customers inserted: {inserted_count}")
        print(f"Existing customers skipped: {skipped_count}")

        total_customers = (
            db.query(Customer)
            .filter(Customer.is_active == True)
            .count()
        )

        print(
            f"Active customers in database: {total_customers}"
        )

    except (SQLAlchemyError, ValueError, TypeError) as error:

        db.rollback()

        print("\nCustomer import failed!")
        print("Error:", error)

        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_customers()
