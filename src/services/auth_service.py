import hashlib

class AuthService:
    def __init__(self, db):
        self.collection = db["admin_settings"]
        self._initialize_default()

    def _hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def _initialize_default(self):
        admin = self.collection.find_one({"role": "admin"})
        if not admin:
            self.collection.insert_one({
                "role": "admin",
                "password_hash": self._hash_password("admin123")
            })

    def verify_password(self, password):
        admin = self.collection.find_one({"role": "admin"})
        if not admin:
            return False
        return admin.get("password_hash") == self._hash_password(password)

    def change_password(self, current_password, new_password):
        if not self.verify_password(current_password):
            return False
        
        self.collection.update_one(
            {"role": "admin"},
            {"$set": {"password_hash": self._hash_password(new_password)}}
        )
        return True
