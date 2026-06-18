import sqlite3
import pandas as pd

conn = sqlite3.connect("food_wastage.db")

df = pd.read_sql_query(
    "SELECT * FROM Food_Listings LIMIT 5",
    conn
)

print(df.columns)

conn.close()