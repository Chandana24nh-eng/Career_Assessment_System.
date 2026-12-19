from pymongo import MongoClient
from datetime import datetime
import bcrypt
import os
import sqlite3
import uuid
from models.db_config import DatabaseConfig


class User:
    def __init__(self):
        self.use_mongo = False
        self.client = None
        self.db = None
        self.collection = None
        self.sqlite_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "instance",
            "career_assessment.sqlite3",
        )
        os.makedirs(os.path.dirname(self.sqlite_path), exist_ok=True)
        self._init_sqlite()

        try:
            self.client = MongoClient(
                DatabaseConfig.get_mongodb_uri(),
                serverSelectionTimeoutMS=1500,
                connectTimeoutMS=1500,
            )
            self.client.admin.command("ping")
            self.db = self.client[DatabaseConfig.get_mongodb_database()]
            self.collection = self.db["users"]
            self.collection.create_index("email", unique=True)
            self.use_mongo = True
            print("User model connected to MongoDB")
        except Exception as e:
            print(f"MongoDB unavailable ({e}); using SQLite fallback at {self.sqlite_path}")
            self.use_mongo = False

    def _init_sqlite(self):
        with sqlite3.connect(self.sqlite_path, timeout=10) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    phone TEXT DEFAULT '',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def hash_password(self, password):
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt)

    def verify_password(self, password, hashed):
        """Verify password against hash"""
        if isinstance(hashed, str):
            hashed = hashed.encode("utf-8")
        return bcrypt.checkpw(password.encode("utf-8"), hashed)

    def create_user(self, name, email, password, phone=None):
        """Create a new user in MongoDB or SQLite fallback"""
        email = email.strip().lower()
        now = datetime.utcnow()
        hashed_password = self.hash_password(password)

        if self.use_mongo:
            try:
                if self.collection.find_one({"email": email}):
                    return {"error": "User with this email already exists"}, 400
                user_doc = {
                    "name": name,
                    "email": email,
                    "password": hashed_password,
                    "phone": phone or "",
                    "createdAt": now,
                    "updatedAt": now,
                }
                result = self.collection.insert_one(user_doc)
                user_data = {
                    "id": str(result.inserted_id),
                    "name": name,
                    "email": email,
                    "phone": phone or "",
                    "createdAt": now.isoformat(),
                }
                return {"user": user_data}, 201
            except Exception as e:
                print(f"MongoDB create_user failed, falling back to SQLite: {e}")

        try:
            with sqlite3.connect(self.sqlite_path, timeout=10) as conn:
                existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
                if existing:
                    return {"error": "User with this email already exists"}, 400
                uid = uuid.uuid4().hex
                pw_str = hashed_password.decode("utf-8")
                conn.execute(
                    "INSERT INTO users (id, name, email, password, phone, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (uid, name, email, pw_str, phone or "", now.isoformat(), now.isoformat()),
                )
            return {
                "user": {
                    "id": uid,
                    "name": name,
                    "email": email,
                    "phone": phone or "",
                    "createdAt": now.isoformat(),
                }
            }, 201
        except Exception as e:
            return {"error": str(e)}, 500

    def find_user_by_email(self, email):
        """Find a user by email"""
        email = email.strip().lower()
        if self.use_mongo:
            try:
                user = self.collection.find_one({"email": email})
                if user:
                    return user
            except Exception as e:
                print(f"Error finding user in MongoDB: {e}")

        try:
            with sqlite3.connect(self.sqlite_path, timeout=10) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
                if row:
                    return {
                        "_id": row["id"],
                        "name": row["name"],
                        "email": row["email"],
                        "password": row["password"],
                        "phone": row["phone"],
                        "createdAt": row["created_at"],
                    }
        except Exception as e:
            print(f"Error finding user in SQLite: {e}")
        return None

    def authenticate_user(self, email, password):
        """Authenticate user with email and password"""
        try:
            user = self.find_user_by_email(email)
            if not user:
                return {"error": "User not found"}, 404

            if not self.verify_password(password, user["password"]):
                return {"error": "Invalid password"}, 401

            created_at = user["createdAt"]
            if hasattr(created_at, "isoformat"):
                created_at = created_at.isoformat()

            user_data = {
                "id": str(user["_id"]),
                "name": user["name"],
                "email": user["email"],
                "phone": user.get("phone", ""),
                "createdAt": created_at,
            }
            return {"user": user_data}, 200
        except Exception as e:
            return {"error": str(e)}, 500

    def update_user(self, user_id, update_data):
        """Update user information"""
        if "password" in update_data:
            del update_data["password"]
        now = datetime.utcnow()

        if self.use_mongo:
            try:
                update_data["updatedAt"] = now
                result = self.collection.update_one({"_id": user_id}, {"$set": update_data})
                if result.matched_count > 0:
                    return {"message": "User updated successfully"}, 200
            except Exception as e:
                print(f"MongoDB update_user failed: {e}")

        try:
            allowed = {k: v for k, v in update_data.items() if k in ("name", "phone")}
            if not allowed:
                return {"message": "User updated successfully"}, 200
            sets = ", ".join(f"{k} = ?" for k in allowed)
            vals = list(allowed.values()) + [now.isoformat(), str(user_id)]
            with sqlite3.connect(self.sqlite_path, timeout=10) as conn:
                cur = conn.execute(f"UPDATE users SET {sets}, updated_at = ? WHERE id = ?", vals)
                if cur.rowcount == 0:
                    return {"error": "User not found"}, 404
            return {"message": "User updated successfully"}, 200
        except Exception as e:
            return {"error": str(e)}, 500

    def get_user_by_id(self, user_id):
        """Get user by ID"""
        if self.use_mongo:
            try:
                user = self.collection.find_one({"_id": user_id})
                if user:
                    return {
                        "id": str(user["_id"]),
                        "name": user["name"],
                        "email": user["email"],
                        "phone": user.get("phone", ""),
                        "createdAt": user["createdAt"],
                    }
            except Exception:
                pass

        try:
            with sqlite3.connect(self.sqlite_path, timeout=10) as conn:
                conn.row_factory = sqlite3.Row
                row = conn.execute("SELECT * FROM users WHERE id = ?", (str(user_id),)).fetchone()
                if row:
                    return {
                        "id": row["id"],
                        "name": row["name"],
                        "email": row["email"],
                        "phone": row["phone"],
                        "createdAt": row["created_at"],
                    }
        except Exception:
            pass
        return None
