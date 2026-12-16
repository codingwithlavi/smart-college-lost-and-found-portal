"""
Database Initialization Script for Smart College Lost & Found Portal.
Executes database/schema.sql to create database and tables.
"""
import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "smart_lost_found")

def init_database():
    try:
        # Step 1: Connect to MySQL server (without selecting database)
        conn = mysql.connector.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD
        )
        cursor = conn.cursor()

        schema_path = os.path.join(os.path.dirname(__file__), "..", "database", "schema.sql")
        with open(schema_path, "r", encoding="utf-8") as f:
            sql_script = f.read()

        statements = sql_script.split(";")
        for stmt in statements:
            stmt = stmt.strip()
            if stmt:
                try:
                    cursor.execute(stmt)
                except Error as e:
                    print(f"Notice: {e}")

        conn.commit()
        cursor.close()
        conn.close()
        print(f"SUCCESS: Database '{DB_NAME}' and all tables initialized successfully!")
        return True
    except Error as e:
        print(f"ERROR connecting to MySQL ({DB_HOST}:{DB_PORT}): {e}")
        if e.errno == 1045:
            print("👉 Reason: Access denied for MySQL user. Please check your DB_PASSWORD in .env")
        elif e.errno == 2003:
            print("👉 Reason: Cannot connect to MySQL server. Please ensure MySQL service is running on port 3306.")
        return False

if __name__ == "__main__":
    init_database()
