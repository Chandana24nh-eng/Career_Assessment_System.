from pymongo import MongoClient
from datetime import datetime
import bcrypt
import os
from models.db_config import DatabaseConfig

class User:
    def __init__(self):
        # Connect to MongoDB
        self.client = MongoClient(DatabaseConfig.get_mongodb_uri())
        self.db = self.client[DatabaseConfig.get_mongodb_database()]
        self.collection = self.db['users']

        # Create unique index on email for uniqueness constraint
        self.collection.create_index('email', unique=True)

    def hash_password(self, password):
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt)

    def verify_password(self, password, hashed):
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed)

    def create_user(self, name, email, password, phone=None):
        """Create a new user in MongoDB"""
        try:
            # Check if user already exists
            existing_user = self.collection.find_one({'email': email})
            if existing_user:
                return {'error': 'User with this email already exists'}, 400

            # Hash the password
            hashed_password = self.hash_password(password)

            # Create user document
            user_doc = {
                'name': name,
                'email': email,
                'password': hashed_password,
                'phone': phone or '',
                'createdAt': datetime.utcnow(),
                'updatedAt': datetime.utcnow()
            }

            # Insert user into database
            result = self.collection.insert_one(user_doc)

            # Return user data without password
            user_data = {
                'id': str(result.inserted_id),
                'name': name,
                'email': email,
                'phone': phone or '',
                'createdAt': user_doc['createdAt']
            }

            return {'user': user_data}, 201

        except Exception as e:
            return {'error': str(e)}, 500

    def find_user_by_email(self, email):
        """Find a user by email"""
        try:
            user = self.collection.find_one({'email': email})
            return user
        except Exception as e:
            print(f"Error finding user: {e}")
            return None

    def authenticate_user(self, email, password):
        """Authenticate user with email and password"""
        try:
            user = self.find_user_by_email(email)
            if not user:
                return {'error': 'User not found'}, 404

            # Verify password
            if not self.verify_password(password, user['password']):
                return {'error': 'Invalid password'}, 401

            # Return user data without password
            user_data = {
                'id': str(user['_id']),
                'name': user['name'],
                'email': user['email'],
                'phone': user.get('phone', ''),
                'createdAt': user['createdAt']
            }

            return {'user': user_data}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def update_user(self, user_id, update_data):
        """Update user information"""
        try:
            # Remove password from update data to avoid accidental password updates
            if 'password' in update_data:
                del update_data['password']

            update_data['updatedAt'] = datetime.utcnow()

            result = self.collection.update_one(
                {'_id': user_id},
                {'$set': update_data}
            )

            if result.matched_count == 0:
                return {'error': 'User not found'}, 404

            return {'message': 'User updated successfully'}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def get_user_by_id(self, user_id):
        """Get user by ID"""
        try:
            user = self.collection.find_one({'_id': user_id})
            if not user:
                return None

            return {
                'id': str(user['_id']),
                'name': user['name'],
                'email': user['email'],
                'phone': user.get('phone', ''),
                'createdAt': user['createdAt']
            }
        except Exception as e:
            print(f"Error getting user: {e}")
            return None