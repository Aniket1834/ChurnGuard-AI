
import pandas as pd
from pathlib import Path

# Dataset path
DATASET_PATH = Path(
    "data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv"
)

print("=" * 60)
print("CHURNGUARD AI - DATASET INSPECTION")
print("=" * 60)

# Check whether dataset exists
if not DATASET_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

# Load dataset
df = pd.read_csv(DATASET_PATH)

# 1. Dataset shape
print("\n1. DATASET SHAPE")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

# 2. Column names
print("\n2. COLUMN NAMES")
print(df.columns.tolist())

# 3. First five records
print("\n3. FIRST FIVE RECORDS")
print(df.head().to_string())

# 4. Data types
print("\n4. DATA TYPES")
print(df.dtypes)

# 5. Missing values
print("\n5. MISSING VALUES")
print(df.isnull().sum())

# 6. Duplicate records
print("\n6. DUPLICATE RECORDS")
print(df.duplicated().sum())

# 7. Churn distribution
print("\n7. CHURN DISTRIBUTION")
if "Churn" in df.columns:
    print(df["Churn"].value_counts(dropna=False))

# 8. Statistical summary
print("\n8. STATISTICAL SUMMARY")
print(df.describe(include="all").to_string())

print("\n" + "=" * 60)
print("DATASET INSPECTION COMPLETED")
print("=" * 60)
