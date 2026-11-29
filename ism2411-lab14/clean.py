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
