import pandas as pd
import sqlite3

providers = pd.read_csv("providers_data.csv")
receivers = pd.read_csv("receivers_data.csv")
food = pd.read_csv("food_listings_data.csv")
claims = pd.read_csv("claims_data.csv")

conn = sqlite3.connect("food_wastage.db")

providers.to_sql(
    "Providers",
    conn,
    if_exists="replace",
    index=False
)

receivers.to_sql(
    "Receivers",
    conn,
    if_exists="replace",
    index=False
)

food.to_sql(
    "Food_Listings",
    conn,
    if_exists="replace",
    index=False
)

claims.to_sql(
    "Claims",
    conn,
    if_exists="replace",
    index=False
)

conn.close()

print("Database Created Successfully")