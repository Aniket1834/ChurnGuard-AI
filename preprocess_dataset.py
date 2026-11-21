
import pandas as pd
from pathlib import Path

# File paths
RAW_FILE = Path("data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv")
PROCESSED_DIR = Path("data/processed")
OUTPUT_FILE = PROCESSED_DIR / "telco_customer_churn_clean.csv"


def preprocess_dataset():
    print("=" * 60)
    print("CHURNGUARD AI - DATA PREPROCESSING")
    print("=" * 60)

    # Load original dataset
    if not RAW_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {RAW_FILE}")

    df = pd.read_csv(RAW_FILE)

    original_rows = len(df)

    print("\nOriginal records:", original_rows)

    # 1. Remove unnecessary whitespace from text columns
    text_columns = df.select_dtypes(include=["object"]).columns

    for column in text_columns:
        df[column] = df[column].str.strip()

    # 2. Check duplicate customer IDs
    duplicate_ids = df["customerID"].duplicated().sum()

    print("Duplicate customer IDs:", duplicate_ids)

    if duplicate_ids > 0:
        raise ValueError("Duplicate customer IDs found. Review before cleaning.")

    # 3. Convert TotalCharges to numeric
    df["TotalCharges"] = pd.to_numeric(
        df["TotalCharges"],
        errors="coerce"
    )

    missing_charges = df["TotalCharges"].isna()
    missing_count = missing_charges.sum()

    print("Missing TotalCharges:", missing_count)

    # 4. Validate missing charges against zero tenure
    zero_tenure = df["tenure"].eq(0)

    if not df.loc[missing_charges, "tenure"].eq(0).all():
        raise ValueError(
            "Missing TotalCharges found for customers with non-zero tenure."
        )

    if missing_count != zero_tenure.sum():
        raise ValueError(
            "Missing TotalCharges count does not match zero-tenure count."
        )

    # 5. Fill valid zero-tenure customer charges with 0
    df.loc[missing_charges, "TotalCharges"] = 0.0

    # 6. Verify remaining missing values
    remaining_missing = df.isnull().sum().sum()

    print("Remaining missing values:", remaining_missing)

    if remaining_missing > 0:
        raise ValueError("Unexpected missing values remain in the dataset.")

    # 7. Validate numeric columns
    numeric_columns = [
        "SeniorCitizen",
        "tenure",
        "MonthlyCharges",
        "TotalCharges"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="raise")

    # 8. Create processed directory if necessary
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    # 9. Save cleaned dataset
    df.to_csv(OUTPUT_FILE, index=False)

    # 10. Final verification
    print("\nFINAL DATASET SUMMARY")
    print("-" * 40)
    print("Original records:", original_rows)
    print("Cleaned records:", len(df))
    print("Total columns:", len(df.columns))
    print("Missing values:", df.isnull().sum().sum())
    print("Duplicate records:", df.duplicated().sum())
    print("TotalCharges data type:", df["TotalCharges"].dtype)
    print("Zero-tenure customers:", zero_tenure.sum())

    print("\nCleaned dataset saved at:")
    print(OUTPUT_FILE)

    print("\nDATA PREPROCESSING COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    preprocess_dataset()
