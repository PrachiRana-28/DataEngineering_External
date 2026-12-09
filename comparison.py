
import pandas as pd
import duckdb
import time

print("TASK 4 - ETL VS ELT COMPARISON")

con = duckdb.connect("online_retail.duckdb")

# =====================================
# STEP 1: ROW COUNT COMPARISON
# =====================================

print("\nSTEP 1 - ROW COUNT COMPARISON")

etl_count = con.execute(
    "SELECT COUNT(*) FROM etl_sales"
).fetchone()[0]

elt_count = con.execute(
    "SELECT COUNT(*) FROM elt_sales"
).fetchone()[0]

raw_count = con.execute(
    "SELECT COUNT(*) FROM raw_sales"
).fetchone()[0]

print("Original Rows:", raw_count)
print("ETL Output Rows:", etl_count)
print("ELT Output Rows:", elt_count)

# =====================================
# STEP 2: COLUMN COMPARISON
# =====================================

print("\nSTEP 2 - COLUMN COMPARISON")

etl_columns = con.execute(
    "SELECT * FROM etl_sales LIMIT 0"
).df().columns.tolist()

elt_columns = con.execute(
    "SELECT * FROM elt_sales LIMIT 0"
).df().columns.tolist()

print("ETL Columns:", etl_columns)
print("ELT Columns:", elt_columns)

print("Columns Match:", etl_columns == elt_columns)

# =====================================
# STEP 3: COUNTRY-WISE SALES
# =====================================

print("\nSTEP 3 - COUNTRY-WISE SALES")

start = time.perf_counter()

etl_country = con.execute("""
SELECT Country, SUM(SalesAmount) AS TotalSales
FROM etl_sales
GROUP BY Country
ORDER BY TotalSales DESC
""").df()

etl_query_time = time.perf_counter() - start

start = time.perf_counter()

elt_country = con.execute("""
SELECT Country, SUM(SalesAmount) AS TotalSales
FROM elt_sales
GROUP BY Country
ORDER BY TotalSales DESC
""").df()

elt_query_time = time.perf_counter() - start

print("\nETL COUNTRY-WISE SALES:")
print(etl_country)

print("\nELT COUNTRY-WISE SALES:")
print(elt_country)

# =====================================
# STEP 4: TOP FIVE COUNTRIES
# =====================================

print("\nSTEP 4 - TOP FIVE COUNTRIES")

print("\nETL TOP FIVE:")
print(etl_country.head(5))

print("\nELT TOP FIVE:")
print(elt_country.head(5))

# =====================================
# STEP 5: PERFORMANCE COMPARISON
# =====================================

print("\nSTEP 5 - PERFORMANCE COMPARISON")

etl_processing_time = 0.852 + 0.5841
elt_processing_time = 0.5143 + 0.6074

comparison = pd.DataFrame({
    "Pipeline": ["ETL", "ELT"],
    "Input Rows": [raw_count, raw_count],
    "Output Rows": [etl_count, elt_count],
    "Processing Time": [
        round(etl_processing_time, 4),
        round(elt_processing_time, 4)
    ],
    "Query Time": [
        round(etl_query_time, 6),
        round(elt_query_time, 6)
    ]
})

print("\nFINAL COMPARISON TABLE:")
print(comparison)

# Compare sales after rounding
sales_match = etl_country.round(2).equals(
    elt_country.round(2)
)

print("\nCountry-wise results match:", sales_match)

# =====================================
# STEP 6: SAVE CSV FILES
# =====================================

print("\nSTEP 6 - SAVING RESULTS")

etl_country.to_csv(
    "output/etl_country_sales.csv", index=False
)

elt_country.to_csv(
    "output/elt_country_sales.csv", index=False
)

comparison.to_csv(
    "output/pipeline_comparison.csv", index=False
)

print("CSV Files Saved Successfully!")

print("\nTASK 4 COMPLETED SUCCESSFULLY!")

con.close()
