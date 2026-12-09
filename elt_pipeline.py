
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

etl_df = df.copy()

start = time.perf_counter()

etl_df["Description"] = etl_df["Description"].str.strip()
etl_df["Country"] = etl_df["Country"].str.strip()

etl_df["InvoiceNo"] = etl_df["InvoiceNo"].astype(str)
etl_df["StockCode"] = etl_df["StockCode"].astype(str)

etl_df["Quantity"] = pd.to_numeric(
    etl_df["Quantity"], errors="coerce"
)

etl_df["UnitPrice"] = pd.to_numeric(
    etl_df["UnitPrice"], errors="coerce"
)

etl_df = etl_df.dropna(
    subset=["InvoiceNo", "StockCode", "InvoiceDate",
            "Quantity", "UnitPrice"]
)

etl_df = etl_df[
    ~etl_df["InvoiceNo"].str.startswith("C")
]

etl_df = etl_df[
    (etl_df["Quantity"] > 0) &
    (etl_df["UnitPrice"] > 0)
].copy()

etl_df["Quantity"] = etl_df["Quantity"].astype(int)

etl_df["SalesAmount"] = (
    etl_df["Quantity"] * etl_df["UnitPrice"]
)

transform_time = time.perf_counter() - start

print("\nETL Transformation Time:", round(transform_time, 4))
print("ETL Cleaned Rows:", len(etl_df))

con = duckdb.connect("online_retail.duckdb")

start = time.perf_counter()

con.register("temp_table", etl_df)

con.execute("""
CREATE OR REPLACE TABLE etl_sales AS
SELECT * FROM temp_table
""")

con.unregister("temp_table")

load_time = time.perf_counter() - start

print("ETL Load Time:", round(load_time, 4))
print("ETL Output Rows:",
      con.execute("SELECT COUNT(*) FROM etl_sales").fetchone()[0])

print("\nTASK 2 COMPLETED!")

# =====================================
# TASK 3: ELT PIPELINE
# =====================================

print("\nTASK 3 - ELT PIPELINE")

# Load original data into DuckDB
raw_df = df.copy()

raw_df["InvoiceNo"] = raw_df["InvoiceNo"].astype(str)
raw_df["StockCode"] = raw_df["StockCode"].astype(str)

start = time.perf_counter()

con.register("raw_temp", raw_df)

con.execute("""
CREATE OR REPLACE TABLE raw_sales AS
SELECT * FROM raw_temp
""")

con.unregister("raw_temp")

raw_load_time = time.perf_counter() - start

print("\nOriginal Data Loaded into DuckDB!")
print("Raw Rows:",
      con.execute("SELECT COUNT(*) FROM raw_sales").fetchone()[0])
print("Raw Load Time:", round(raw_load_time, 4), "seconds")

# Perform transformation using SQL
start = time.perf_counter()

con.execute("""
CREATE OR REPLACE TABLE elt_sales AS
SELECT
    TRIM(InvoiceNo) AS InvoiceNo,
    TRIM(StockCode) AS StockCode,
    TRIM(Description) AS Description,
    CAST(Quantity AS BIGINT) AS Quantity,
    InvoiceDate,
    CAST(UnitPrice AS DOUBLE) AS UnitPrice,
    CustomerID,
    TRIM(Country) AS Country,
    CAST(Quantity AS DOUBLE) * UnitPrice AS SalesAmount
FROM raw_sales
WHERE InvoiceNo IS NOT NULL
AND StockCode IS NOT NULL
AND InvoiceDate IS NOT NULL
AND UPPER(TRIM(InvoiceNo)) NOT LIKE 'C%'
AND TRY_CAST(Quantity AS DOUBLE) > 0
AND TRY_CAST(UnitPrice AS DOUBLE) > 0
""")

sql_time = time.perf_counter() - start

elt_count = con.execute(
    "SELECT COUNT(*) FROM elt_sales"
).fetchone()[0]

print("\nELT SQL TRANSFORMATION COMPLETED!")
print("ELT Output Rows:", elt_count)
print("SQL Transformation Time:", round(sql_time, 4), "seconds")

print("\nFirst Five ELT Records:")
print(con.execute(
    "SELECT * FROM elt_sales LIMIT 5"
).df())

print("\nTASK 3 COMPLETED SUCCESSFULLY!")

con.close()
