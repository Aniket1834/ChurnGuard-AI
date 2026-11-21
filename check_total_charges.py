
import pandas as pd

file_path = "data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv"

df = pd.read_csv(file_path)

# Remove leading/trailing whitespace
total_charges = df["TotalCharges"].astype(str).str.strip()

# Identify blank values
blank_mask = total_charges.eq("")

print("=" * 55)
print("TOTAL CHARGES DATA QUALITY CHECK")
print("=" * 55)

print("\nOriginal data type:")
print(df["TotalCharges"].dtype)

print("\nBlank TotalCharges values:")
print(blank_mask.sum())

print("\nRows with blank TotalCharges:")
print(
    df.loc[blank_mask, ["customerID", "tenure", "MonthlyCharges", "TotalCharges"]]
)

# Convert to numeric for validation
numeric_charges = pd.to_numeric(total_charges, errors="coerce")

print("\nValues that cannot be converted to numbers:")
print(numeric_charges.isna().sum())

print("\nTenure = 0 customer count:")
print((df["tenure"] == 0).sum())

print("\nData type after numeric conversion:")
print(numeric_charges.dtype)

print("\nInspection completed.")
