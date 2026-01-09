# app/utils/password_store.py
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import os

class PasswordStore:
    def __init__(self, master_key=None):
        # In production, use a secure master key
        self.master_key = master_key or os.urandom(32)
        self.fernet = Fernet(base64.urlsafe_b64encode(self.master_key))
    
    def encrypt_password(self, password: str) -> str:
        """Encrypt password"""
        encrypted = self.fernet.encrypt(password.encode())
        return encrypted.decode()
    
    def decrypt_password(self, encrypted_password: str) -> str:
        """Decrypt password"""
        decrypted = self.fernet.decrypt(encrypted_password.encode())
        return decrypted.decode()

# Usage in login window:
# password_store = PasswordStore()
# encrypted = password_store.encrypt_password(password)
# db_handler.set_app_config('stored_password', encrypted)
# 
# To decrypt:
# encrypted = db_handler.get_app_config('stored_password')
# if encrypted:
#     password = password_store.decrypt_password(encrypted)