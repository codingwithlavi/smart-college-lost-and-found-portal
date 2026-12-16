"""
MySQL Connection Test Script
Run this script to verify your .env MySQL settings.
"""
import os
import mysql.connector
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

host = os.getenv("DB_HOST", "localhost")
port = int(os.getenv("DB_PORT", 3306))
user = os.getenv("DB_USER", "root")
password = os.getenv("DB_PASSWORD", "")
database = os.getenv("DB_NAME", "smart_lost_found")

print(f"Connecting to MySQL with: Host={host}, Port={port}, User={user}, DB={database}")

try:
    conn = mysql.connector.connect(
        host=host,
        port=port,
        user=user,
        password=password
    )
    if conn.is_connected():
        print(f"SUCCESS: Connected to MySQL server successfully!")
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database}`")
        cursor.execute(f"USE `{database}`")
        cursor.execute("SHOW TABLES")
        tables = [t[0] for t in cursor.fetchall()]
        print(f"SUCCESS: Database '{database}' selected. Existing tables: {tables}")
        cursor.close()
        conn.close()
except mysql.connector.Error as e:
    print(f"\nFAILED to connect: Error {e.errno}: {e.msg}")
    if e.errno == 1045:
        print("\n--> REASON: Access denied for MySQL user 'root'.")
        print("--> ACTION: Open .env and set DB_PASSWORD=your_mysql_root_password")
    elif e.errno == 2003:
        print(f"\n--> REASON: Cannot connect to MySQL server at {host}:{port}.")
        print("--> ACTION: Make sure the Windows MySQL service is running.")

