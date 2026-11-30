import sqlite3
import pandas as pd

DB_NAME = "system_data.db"
CSV_FILE = "cloud_dataset.csv"   # change if name different


def init_db():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_csv(CSV_FILE)

    df.to_sql("metrics", conn, if_exists="replace", index=False)

    conn.close()
    print("Database created and dataset loaded.")


def delete_row(row_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute("DELETE FROM metrics WHERE rowid=?", (row_id,))
    conn.commit()
    conn.close()

    return f"Row {row_id} deleted."


def recover_last_deleted(row_data):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    placeholders = ",".join(["?"] * len(row_data))
    cur.execute(f"INSERT INTO metrics VALUES ({placeholders})", row_data)

    conn.commit()
    conn.close()

    return "Row recovered."
