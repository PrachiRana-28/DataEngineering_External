
import pandas as pd
import duckdb
import time

# =====================================
# TASK 1: DATASET INSPECTION
# =====================================

print("TASK 1 - DATASET INSPECTION")

file_path = "data/Online Retail.xlsx"

df = pd.read_excel(file_path)

print("\nFirst Five Rows:")
print(df.head())

print("\nDataset Shape:")
print(df.shape)

print("\nColumn Names:")
print(df.columns)

print("\nData Types:")
print(df.dtypes)

print("\nMissing Values:")
print(df.isnull().sum())

original_rows = len(df)

print("\nOriginal Row Count:", original_rows)
print("\nTASK 1 COMPLETED!")

# =====================================
# TASK 2: ETL PIPELINE
# =====================================

print("\nTASK 2 - ETL PIPELINE")

# Create a copy of original data
etl_df = df.copy()

start = time.perf_counter()

# Remove extra spaces
etl_df["Description"] = etl_df["Description"].str.strip()
etl_df["Country"] = etl_df["Country"].str.strip()

# Convert columns to correct types
etl_df["InvoiceNo"] = etl_df["InvoiceNo"].astype(str)
etl_df["StockCode"] = etl_df["StockCode"].astype(str)

etl_df["Quantity"] = pd.to_numeric(
    etl_df["Quantity"], errors="coerce"
)

etl_df["UnitPrice"] = pd.to_numeric(
    etl_df["UnitPrice"], errors="coerce"
)

# Remove missing required values
etl_df = etl_df.dropna(
    subset=["InvoiceNo", "StockCode", "InvoiceDate"]
)

# Remove invalid numeric values
etl_df = etl_df.dropna(
    subset=["Quantity", "UnitPrice"]
)

# Remove cancelled invoices
etl_df = etl_df[
    ~etl_df["InvoiceNo"].str.startswith("C")
]

# Remove zero and negative values
etl_df = etl_df[
    (etl_df["Quantity"] > 0) &
    (etl_df["UnitPrice"] > 0)
].copy()

# Convert Quantity to integer
etl_df["Quantity"] = etl_df["Quantity"].astype(int)

# Calculate sales amount
etl_df["SalesAmount"] = (
    etl_df["Quantity"] * etl_df["UnitPrice"]
)

transform_time = time.perf_counter() - start

print("\nTransformation Completed!")
print("Original Rows:", original_rows)
print("Cleaned Rows:", len(etl_df))
print("Transformation Time:", round(transform_time, 4), "seconds")

# =====================================
# LOAD DATA INTO DUCKDB
# =====================================

con = duckdb.connect("online_retail.duckdb")

start = time.perf_counter()

con.register("temp_table", etl_df)

con.execute("""
CREATE OR REPLACE TABLE etl_sales AS
SELECT *
FROM temp_table
""")

con.unregister("temp_table")

load_time = time.perf_counter() - start

# Verify table
count = con.execute(
    "SELECT COUNT(*) FROM etl_sales"
).fetchone()[0]

print("\nETL DATA LOADED SUCCESSFULLY!")
print("Table Name: etl_sales")
print("Output Rows:", count)
print("Load Time:", round(load_time, 4), "seconds")

# Display cleaned data
print("\nFirst Five Cleaned Records:")
print(
    con.execute(
        "SELECT * FROM etl_sales LIMIT 5"
    ).df()
)

print("\nTASK 2 COMPLETED SUCCESSFULLY!")

con.close()
