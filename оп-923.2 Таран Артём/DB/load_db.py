import pandas as pd
import sqlite3

db = sqlite3.connect('db.sqlite3')
for name, df in pd.read_excel('result.xlsx', sheet_name=None).items():
    df.to_sql(name, db, if_exists='replace', index=False)