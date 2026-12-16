import os
import sys
import uuid
import sqlite3
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv

# Try importing mysql.connector
try:
    import mysql.connector
    from mysql.connector import Error as MySQLError
    HAS_MYSQL = True
except ImportError:
    HAS_MYSQL = False
    MySQLError = Exception

# Load environment variables from .env
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
load_dotenv(os.path.join(os.path.dirname(__file__), "python backend", ".env"))

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__, static_folder=None)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

# Database Configuration
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", 3306))
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_NAME = os.getenv("DB_NAME", "smart_lost_found")

# SQLite fallback path
SQLITE_DB_PATH = os.path.join(BASE_DIR, "database", "smart_lost_found.db")
os.makedirs(os.path.join(BASE_DIR, "database"), exist_ok=True)

class DatabaseManager:
    """Manages MySQL connection with automatic tables init and graceful SQLite fallback"""
    def __init__(self):
        self.db_type = None # 'mysql' or 'sqlite'

    def try_mysql_connection(self):
        if not HAS_MYSQL:
            return None
        try:
            conn = mysql.connector.connect(
                host=DB_HOST,
                port=DB_PORT,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                connection_timeout=5
            )
            if conn.is_connected():
                self.init_mysql_tables(conn)
                self.db_type = "mysql"
                return conn
        except MySQLError as e:
            if getattr(e, "errno", None) == 1049:
                try:
                    server_conn = mysql.connector.connect(
                        host=DB_HOST,
                        port=DB_PORT,
                        user=DB_USER,
                        password=DB_PASSWORD,
                        connection_timeout=5
                    )
                    if server_conn.is_connected():
                        cur = server_conn.cursor()
                        cur.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}`")
                        cur.close()
                        server_conn.close()
                    conn = mysql.connector.connect(
                        host=DB_HOST,
                        port=DB_PORT,
                        user=DB_USER,
                        password=DB_PASSWORD,
                        database=DB_NAME,
                        connection_timeout=5
                    )
                    if conn.is_connected():
                        self.init_mysql_tables(conn)
                        self.db_type = "mysql"
                        return conn
                except Exception as inner_e:
                    print(f"[MySQL Notice] Could not connect to MySQL: {inner_e}")
                    return None
            print(f"[MySQL Notice] Could not connect to MySQL: {e}")
            return None
        except Exception as e:
            print(f"[MySQL Notice] Could not connect to MySQL: {e}")
            return None

    def init_mysql_tables(self, conn):
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                email VARCHAR(120) NOT NULL UNIQUE,
                student_id VARCHAR(50) NOT NULL UNIQUE,
                mobile VARCHAR(15) NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                role VARCHAR(20) DEFAULT 'student',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS lost_items (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                item_name VARCHAR(100) NOT NULL,
                category VARCHAR(50) DEFAULT 'Other',
                description TEXT NOT NULL,
                date_lost DATE NOT NULL,
                location VARCHAR(150) NOT NULL,
                image_url VARCHAR(255) DEFAULT NULL,
                contact_phone VARCHAR(20) DEFAULT NULL,
                contact_email VARCHAR(120) DEFAULT NULL,
                status VARCHAR(20) DEFAULT 'lost',
                date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS found_items (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NULL,
                item_name VARCHAR(100) NOT NULL,
                category VARCHAR(50) DEFAULT 'Other',
                description TEXT NOT NULL,
                date_found DATE NOT NULL,
                location VARCHAR(150) NOT NULL,
                storage_location VARCHAR(150) DEFAULT 'Campus Security Desk',
                image_url VARCHAR(255) DEFAULT NULL,
                contact_phone VARCHAR(20) DEFAULT NULL,
                contact_email VARCHAR(120) DEFAULT NULL,
                status VARCHAR(20) DEFAULT 'found',
                date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS claims (
                id INT AUTO_INCREMENT PRIMARY KEY,
                item_type VARCHAR(20) NOT NULL,
                item_id INT NOT NULL,
                claimant_id INT NOT NULL,
                proof_description TEXT NOT NULL,
                status VARCHAR(20) DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (claimant_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        conn.commit()
        cur.close()

    def init_sqlite_tables(self, conn):
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                student_id TEXT NOT NULL UNIQUE,
                mobile TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'student',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS lost_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                item_name TEXT NOT NULL,
                category TEXT DEFAULT 'Other',
                description TEXT NOT NULL,
                date_lost TEXT NOT NULL,
                location TEXT NOT NULL,
                image_url TEXT,
                contact_phone TEXT,
                contact_email TEXT,
                status TEXT DEFAULT 'lost',
                date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS found_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                item_name TEXT NOT NULL,
                category TEXT DEFAULT 'Other',
                description TEXT NOT NULL,
                date_found TEXT NOT NULL,
                location TEXT NOT NULL,
                storage_location TEXT DEFAULT 'Campus Security Desk',
                image_url TEXT,
                contact_phone TEXT,
                contact_email TEXT,
                status TEXT DEFAULT 'found',
                date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS claims (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_type TEXT NOT NULL,
                item_id INTEGER NOT NULL,
                claimant_id INTEGER NOT NULL,
                proof_description TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (claimant_id) REFERENCES users(id)
            )
        """)
        conn.commit()
        cur.close()

    def get_connection(self):
        # 1. Try MySQL first
        conn = self.try_mysql_connection()
        if conn:
            return conn, "mysql"

        # 2. Fallback to SQLite
        try:
            sqlite_conn = sqlite3.connect(SQLITE_DB_PATH)
            sqlite_conn.row_factory = sqlite3.Row
            self.init_sqlite_tables(sqlite_conn)
            self.db_type = "sqlite"
            return sqlite_conn, "sqlite"
        except Exception as e:
            print(f"[Database Error] Failed to open SQLite fallback: {e}")
            return None, None

db_manager = DatabaseManager()

# Helper for executing parameterized queries across MySQL and SQLite
def execute_query(sql, params=(), fetch_one=False, fetch_all=False, return_id=False):
    conn, engine = db_manager.get_connection()
    if not conn:
        raise Exception("Database connection failed")

    try:
        if engine == "mysql":
            # For MySQL %s placeholders
            cursor = conn.cursor(dictionary=True)
            cursor.execute(sql, params)
            if return_id:
                conn.commit()
                last_id = cursor.lastrowid
                cursor.close()
                conn.close()
                return last_id
            if fetch_one:
                row = cursor.fetchone()
                cursor.close()
                conn.close()
                return row
            if fetch_all:
                rows = cursor.fetchall()
                cursor.close()
                conn.close()
                return rows
            conn.commit()
            rows_affected = cursor.rowcount
            cursor.close()
            conn.close()
            return rows_affected
        else:
            # For SQLite (convert %s to ? placeholders)
            sqlite_sql = sql.replace("%s", "?")
            cursor = conn.cursor()
            cursor.execute(sqlite_sql, params)
            if return_id:
                conn.commit()
                last_id = cursor.lastrowid
                cursor.close()
                conn.close()
                return last_id
            if fetch_one:
                row = cursor.fetchone()
                result = dict(row) if row else None
                cursor.close()
                conn.close()
                return result
            if fetch_all:
                rows = [dict(r) for r in cursor.fetchall()]
                cursor.close()
                conn.close()
                return rows
            conn.commit()
            rows_affected = cursor.rowcount
            cursor.close()
            conn.close()
            return rows_affected
    except Exception as e:
        try:
            conn.close()
        except Exception:
            pass
        raise e

# ==========================================================
# Frontend Static Routing (Direct browser access on port 5000)
# ==========================================================

ALLOWED_STATIC_EXTENSIONS = {
    ".html", ".css", ".js", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".ico", ".webp", ".woff", ".woff2", ".ttf", ".map"
}
BLOCKED_PATH_PREFIXES = (".", "database/", "python backend/", "__pycache__/")

@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")

@app.route("/<path:filename>")
def serve_static(filename):
    normalized = filename.replace("\\", "/").lstrip("/")
    ext = os.path.splitext(normalized)[1].lower()
    if normalized.startswith(BLOCKED_PATH_PREFIXES) or "/." in normalized or ext not in ALLOWED_STATIC_EXTENSIONS:
        return jsonify({"error": f"Resource '{filename}' not found"}), 404
    file_path = os.path.join(BASE_DIR, normalized)
    if os.path.isfile(file_path):
        return send_from_directory(BASE_DIR, normalized)
    return jsonify({"error": f"Resource '{filename}' not found"}), 404

# ==========================================================
# Health Check Endpoint
# ==========================================================

@app.route("/api/health/db", methods=["GET"])
@app.route("/test-db", methods=["GET"])
def health_check_db():
    try:
        conn, engine = db_manager.get_connection()
        if conn:
            conn.close()
            return jsonify({
                "status": "healthy",
                "database_engine": engine.upper(),
                "database_name": DB_NAME if engine == "mysql" else "smart_lost_found.db",
                "host": DB_HOST if engine == "mysql" else "local_file",
                "message": f"Database ({engine.upper()}) is connected and functioning properly!"
            }), 200
        return jsonify({
            "status": "unhealthy",
            "error": "Could not connect to database."
        }), 500
    except Exception as e:
        return jsonify({"status": "unhealthy", "error": str(e)}), 500

# ==========================================================
# Authentication Endpoints (/api/register, /api/login, /api/logout)
# ==========================================================

@app.route("/api/register", methods=["POST"])
@app.route("/api/auth/register", methods=["POST"])
def register():
    try:
        data = request.get_json() or {}
        name = data.get("name", "").strip()
        email = data.get("email", "").strip().lower()
        student_id = data.get("student_id", data.get("studentId", "")).strip().upper()
        mobile = data.get("mobile", "").strip()
        password = data.get("password", "")

        if not all([name, email, student_id, mobile, password]):
            return jsonify({"error": "All fields are required"}), 400

        if len(password) < 6:
            return jsonify({"error": "Password must be at least 6 characters long"}), 400

        existing = execute_query("SELECT id, email, student_id FROM users WHERE email = %s OR student_id = %s", (email, student_id), fetch_one=True)
        if existing:
            if existing["email"] == email:
                return jsonify({"error": "An account with this email already exists"}), 409
            return jsonify({"error": "An account with this Student ID already exists"}), 409

        password_hash = generate_password_hash(password)
        sql = "INSERT INTO users (name, email, student_id, mobile, password_hash) VALUES (%s, %s, %s, %s, %s)"
        user_id = execute_query(sql, (name, email, student_id, mobile, password_hash), return_id=True)

        return jsonify({"message": "Registration successful! You can now log in.", "user_id": user_id}), 201
    except Exception as e:
        print(f"[Register Error] {e}")
        return jsonify({"error": "Failed to register student"}), 500

@app.route("/api/login", methods=["POST"])
@app.route("/api/auth/login", methods=["POST"])
def login():
    try:
        data = request.get_json() or {}
        email = data.get("email", "").strip().lower()
        password = data.get("password", "")

        if not email or not password:
            return jsonify({"error": "Email and password are required"}), 400

        user = execute_query("SELECT * FROM users WHERE email = %s", (email,), fetch_one=True)
        if not user or not check_password_hash(user["password_hash"], password):
            return jsonify({"error": "Invalid email or password"}), 401

        token = str(uuid.uuid4())
        return jsonify({
            "message": "Login successful!",
            "token": token,
            "user_id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "student_id": user["student_id"],
            "mobile": user["mobile"],
            "role": user.get("role", "student")
        }), 200
    except Exception as e:
        print(f"[Login Error] {e}")
        return jsonify({"error": "Failed to authenticate student"}), 500

@app.route("/api/logout", methods=["POST"])
@app.route("/api/auth/logout", methods=["POST"])
def logout():
    return jsonify({"message": "Logged out successfully"}), 200

# ==========================================================
# Lost Items Endpoints (/api/lost-items)
# ==========================================================

@app.route("/api/lost-items", methods=["POST"])
def add_lost_item():
    try:
        data = request.get_json() or {}
        item_name = str(data.get("item_name", "")).strip()
        category = str(data.get("category", "Other")).strip()
        description = str(data.get("description", "")).strip()
        date_lost = str(data.get("date_lost", "")).strip()
        location = str(data.get("location", "")).strip()
        contact_phone = str(data.get("contact_phone", data.get("mobile", ""))).strip()
        contact_email = str(data.get("contact_email", "")).strip()
        image_url = data.get("image_url", None)
        user_id = data.get("user_id", None)

        if not item_name or not description or not date_lost or not location:
            return jsonify({"error": "Item name, description, date lost, and location are required"}), 400

        now_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sql = """
            INSERT INTO lost_items (user_id, item_name, category, description, date_lost, location, contact_phone, contact_email, image_url, status, date_posted)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'lost', %s)
        """

        item_id = execute_query(sql, (user_id, item_name, category, description, date_lost, location, contact_phone, contact_email, image_url, now_ts), return_id=True)
        return jsonify({"message": "Lost item reported successfully!", "item_id": item_id}), 201
    except Exception as e:
        print(f"[Lost Item Error] {e}")
        return jsonify({"error": f"Failed to report lost item: {str(e)}"}), 500

@app.route("/api/lost-items", methods=["GET"])
def get_lost_items():
    try:
        items = execute_query("SELECT * FROM lost_items ORDER BY date_posted DESC", fetch_all=True)
        for item in items:
            item["date_lost"] = str(item.get("date_lost") or "")
            item["date_posted"] = str(item.get("date_posted") or "")
        return jsonify({"count": len(items), "items": items}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/lost-items/<int:item_id>", methods=["GET"])
def get_lost_item(item_id):
    try:
        item = execute_query("SELECT * FROM lost_items WHERE id = %s", (item_id,), fetch_one=True)
        if not item:
            return jsonify({"error": "Item not found"}), 404
        item["date_lost"] = str(item.get("date_lost") or "")
        item["date_posted"] = str(item.get("date_posted") or "")
        return jsonify(item), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================================
# Found Items Endpoints (/api/found-items)
# ==========================================================

@app.route("/api/found-items", methods=["POST"])
def add_found_item():
    try:
        data = request.get_json() or {}
        item_name = str(data.get("item_name", "")).strip()
        category = str(data.get("category", "Other")).strip()
        description = str(data.get("description", "")).strip()
        date_found = str(data.get("date_found", "")).strip()
        location = str(data.get("location", "")).strip()
        storage_location = str(data.get("storage_location", "Campus Security Desk")).strip()
        contact_phone = str(data.get("contact_phone", data.get("mobile", ""))).strip()
        contact_email = str(data.get("contact_email", "")).strip()
        image_url = data.get("image_url", None)
        user_id = data.get("user_id", None)

        if not item_name or not description or not date_found or not location:
            return jsonify({"error": "Item name, description, date found, and location are required"}), 400

        now_ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        sql = """
            INSERT INTO found_items (user_id, item_name, category, description, date_found, location, storage_location, contact_phone, contact_email, image_url, status, date_posted)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'found', %s)
        """

        item_id = execute_query(sql, (user_id, item_name, category, description, date_found, location, storage_location, contact_phone, contact_email, image_url, now_ts), return_id=True)
        return jsonify({"message": "Found item reported successfully!", "item_id": item_id}), 201
    except Exception as e:
        print(f"[Found Item Error] {e}")
        return jsonify({"error": f"Failed to report found item: {str(e)}"}), 500

@app.route("/api/found-items", methods=["GET"])
def get_found_items():
    try:
        items = execute_query("SELECT * FROM found_items ORDER BY date_posted DESC", fetch_all=True)
        for item in items:
            item["date_found"] = str(item.get("date_found") or "")
            item["date_posted"] = str(item.get("date_posted") or "")
        return jsonify({"count": len(items), "items": items}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/found-items/<int:item_id>", methods=["GET"])
def get_found_item(item_id):
    try:
        item = execute_query("SELECT * FROM found_items WHERE id = %s", (item_id,), fetch_one=True)
        if not item:
            return jsonify({"error": "Item not found"}), 404
        item["date_found"] = str(item.get("date_found") or "")
        item["date_posted"] = str(item.get("date_posted") or "")
        return jsonify(item), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================================
# Unified Search & Filter Endpoint (/api/items/search, /api/items)
# ==========================================================

@app.route("/api/items", methods=["GET"])
@app.route("/api/items/search", methods=["GET"])
def search_items():
    try:
        query = request.args.get("q", "").strip()
        item_type = request.args.get("type", "all").lower()
        category = request.args.get("category", "").strip()
        location = request.args.get("location", "").strip()

        results = []

        if item_type in ["all", "lost"]:
            lost_sql = "SELECT id, user_id, item_name, category, description, date_lost AS item_date, location, contact_phone, contact_email, image_url, status, date_posted, 'lost' AS type FROM lost_items WHERE 1=1"
            params = []
            if query:
                lost_sql += " AND (item_name LIKE %s OR description LIKE %s OR location LIKE %s)"
                params.extend([f"%{query}%", f"%{query}%", f"%{query}%"])
            if category:
                lost_sql += " AND category = %s"
                params.append(category)
            if location:
                lost_sql += " AND location LIKE %s"
                params.append(f"%{location}%")

            lost_rows = execute_query(lost_sql, tuple(params), fetch_all=True)
            for row in lost_rows:
                row["item_date"] = str(row.get("item_date") or "")
                row["date_posted"] = str(row.get("date_posted") or "")
                results.append(row)

        if item_type in ["all", "found"]:
            found_sql = "SELECT id, user_id, item_name, category, description, date_found AS item_date, location, storage_location, contact_phone, contact_email, image_url, status, date_posted, 'found' AS type FROM found_items WHERE 1=1"
            params = []
            if query:
                found_sql += " AND (item_name LIKE %s OR description LIKE %s OR location LIKE %s OR storage_location LIKE %s)"
                params.extend([f"%{query}%", f"%{query}%", f"%{query}%", f"%{query}%"])
            if category:
                found_sql += " AND category = %s"
                params.append(category)
            if location:
                found_sql += " AND location LIKE %s"
                params.append(f"%{location}%")

            found_rows = execute_query(found_sql, tuple(params), fetch_all=True)
            for row in found_rows:
                row["item_date"] = str(row.get("item_date") or "")
                row["date_posted"] = str(row.get("date_posted") or "")
                results.append(row)

        results.sort(key=lambda x: str(x.get("date_posted", "")), reverse=True)
        return jsonify({"count": len(results), "items": results}), 200
    except Exception as e:
        print(f"[Search Error] {e}")
        return jsonify({"error": "Failed to search items"}), 500

# ==========================================================
# Dashboard & Reports Endpoints
# ==========================================================

@app.route("/api/dashboard/stats", methods=["GET"])
def get_dashboard_stats():
    try:
        lost_count = execute_query("SELECT COUNT(*) as cnt FROM lost_items", fetch_one=True)
        found_count = execute_query("SELECT COUNT(*) as cnt FROM found_items", fetch_one=True)
        rec_lost = execute_query("SELECT COUNT(*) as cnt FROM lost_items WHERE status = 'recovered'", fetch_one=True)
        rec_found = execute_query("SELECT COUNT(*) as cnt FROM found_items WHERE status = 'returned'", fetch_one=True)
        users_count = execute_query("SELECT COUNT(*) as cnt FROM users", fetch_one=True)

        tl = lost_count.get("cnt", 0) if isinstance(lost_count, dict) else (lost_count[0] if lost_count else 0)
        tf = found_count.get("cnt", 0) if isinstance(found_count, dict) else (found_count[0] if found_count else 0)
        rl = rec_lost.get("cnt", 0) if isinstance(rec_lost, dict) else (rec_lost[0] if rec_lost else 0)
        rf = rec_found.get("cnt", 0) if isinstance(rec_found, dict) else (rec_found[0] if rec_found else 0)
        tu = users_count.get("cnt", 0) if isinstance(users_count, dict) else (users_count[0] if users_count else 0)

        return jsonify({
            "total_lost": tl,
            "total_found": tf,
            "total_resolved": rl + rf,
            "total_users": tu
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/user/<int:user_id>/reports", methods=["GET"])
def get_user_reports(user_id):
    try:
        lost = execute_query("SELECT *, 'lost' AS report_type FROM lost_items WHERE user_id = %s ORDER BY date_posted DESC", (user_id,), fetch_all=True)
        found = execute_query("SELECT *, 'found' AS report_type FROM found_items WHERE user_id = %s ORDER BY date_posted DESC", (user_id,), fetch_all=True)

        for i in lost:
            i["date_lost"] = str(i.get("date_lost") or "")
            i["date_posted"] = str(i.get("date_posted") or "")
        for i in found:
            i["date_found"] = str(i.get("date_found") or "")
            i["date_posted"] = str(i.get("date_posted") or "")

        return jsonify({
            "user_id": user_id,
            "lost_items": lost,
            "found_items": found,
            "total_reports": len(lost) + len(found)
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/items/<string:item_type>/<int:item_id>/status", methods=["PUT"])
def update_item_status(item_type, item_id):
    try:
        data = request.get_json() or {}
        new_status = str(data.get("status", "")).strip().lower()

        if item_type not in ["lost", "found"]:
            return jsonify({"error": "Invalid item type"}), 400

        table = "lost_items" if item_type == "lost" else "found_items"
        execute_query(f"UPDATE {table} SET status = %s WHERE id = %s", (new_status, item_id))
        return jsonify({"message": f"Status updated to '{new_status}' successfully"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    conn, engine = db_manager.get_connection()
    if conn:
        conn.close()
    port = int(os.getenv("PORT", os.getenv("FLASK_PORT", 5000)))
    debug_mode = os.getenv("FLASK_DEBUG", "false" if (os.getenv("RENDER") or os.getenv("RAILWAY_ENVIRONMENT") or os.getenv("PORT")) else "true").lower() == "true"
    print("=" * 60)
    print(f"🚀 Smart College Lost & Found Portal running on:")
    print(f"   👉 http://127.0.0.1:{port}")
    print(f"   👉 Active Database Engine: {db_manager.db_type.upper() if db_manager.db_type else 'UNKNOWN'}")
    print("=" * 60)
    app.run(debug=debug_mode, host="0.0.0.0", port=port)

