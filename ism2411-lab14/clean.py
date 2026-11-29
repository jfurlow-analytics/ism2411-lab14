# Self-Assessment
# 1. Filling a value feels most ambiguous because the replacement is an estimate.
#    I would check the original orders and see whether the missing quantities
#    cluster by product or store before choosing a mean.
#
# 2. Yes. The comments explain why dates are essential for a sales timeline, why
#    the quantity estimate excludes placeholders, and why refunds stay in the data.
#
# 3. Three 9,999-unit placeholders pushed the maximum order revenue to $59,994,
#    even though the median was $143.82. I had not expected so few entries to
#    distort the revenue summary that much.

import pandas as pd

# Exercise 1: Inspect the source data
df = pd.read_csv("data/messy_sales.csv")
df.info()
print("\nMissing values in the source:")
print(df.isnull().sum())

# Order ID is missing in 31 of 4,800 rows (0.65%), so those orders lack a key.
# Order Date is missing in 25 rows (0.52%), and the date column is text.
# Quantity Sold is missing in 94 rows (1.96%) and is stored as float64.
# Unit Price is stored as text because it includes currency symbols and commas.

# Exercise 2: Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")
print("\nStandardized columns:", df.columns.tolist())

# Exercise 3: Handle missing values
print("\nShape before dropping rows with missing identifiers or dates:", df.shape)
# Without an order ID or date, we cannot reliably identify or date the sale.
df = df.dropna(subset=["order_id", "order_date"]).copy()
print("Shape after dropping rows with missing identifiers or dates:", df.shape)

# Only a small share of quantities is missing. Estimate those with the mean of
# valid quantities, excluding the 9,999 placeholder so it cannot inflate the
# estimate. Round to the nearest whole unit because quantity is a count.
placeholder_quantity = 9999
mean_quantity = df.loc[df["quantity_sold"].ne(placeholder_quantity), "quantity_sold"].mean()
df["quantity_sold"] = df["quantity_sold"].fillna(round(mean_quantity))
# Blank region and customer IDs remain unknown because there is no reliable
# way to infer them from the other fields.
print("Missing values in targeted columns after filling:")
print(df[["order_id", "order_date", "quantity_sold"]].isnull().sum())

# Exercise 4: Fix types and calculate revenue
dates = pd.to_datetime(df["order_date"], errors="coerce")
failed_dates = dates.isna()
print("\nDates that became NaT on the first pass:", failed_dates.sum())

# A second pass keeps real dates written in other formats. Drop the remaining
# rows because entries like TBD cannot be placed on a sales timeline.
dates.loc[failed_dates] = pd.to_datetime(
    df.loc[failed_dates, "order_date"], format="mixed", errors="coerce"
)
print("Dates recovered from other formats:", dates.loc[failed_dates].notna().sum())
print("Rows dropped for invalid dates:", dates.isna().sum())
df["order_date"] = dates
df = df.dropna(subset=["order_date"]).copy()

df["unit_price"] = (
    df["unit_price"].str.replace("$", "", regex=False).str.replace(",", "", regex=False)
).astype(float)
df["quantity_sold"] = df["quantity_sold"].astype(int)
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print("Data types after conversion:")
print(df.dtypes)

# Exercise 5: Remove exact duplicates so each sale is counted once
print("\nExact duplicate rows:", df.duplicated().sum())
df = df.drop_duplicates()
print("Shape after removing duplicates:", df.shape)

# Exercise 6: Inspect statistics and remove placeholder quantities
print("\nSummary before removing placeholder quantities:")
print(df.describe())
# The $59,994 maximum order revenue comes from 9,999 units at $6 each.
# A data-entry placeholder inflated the quantity and revenue for that order.
# The minimum revenue of -$3,268 is consistent with a large customer refund.
# Returns stay in the data because refunds reduce the business's net revenue.
# Remove the 9,999-unit rows because the actual quantity sold is unknown.
placeholder_rows = df["quantity_sold"].eq(placeholder_quantity)
print("Rows dropped for placeholder quantities:", placeholder_rows.sum())
df = df.loc[~placeholder_rows]
print("Final shape:", df.shape)

# Exercise 7: Export and compare inferred types with explicitly parsed dates
df.to_csv("data/clean_sales.csv", index=False)
print("\nReloading the CSV with default type inference:")
pd.read_csv("data/clean_sales.csv").info()
print("\nReloading with order_date parsed as datetime:")
pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"]).info()
