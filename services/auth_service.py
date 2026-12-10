import hashlib
import hmac
import os
from repositories.user_repository import UserRepository
from models.entities import Usuario

class AuthService:
    def __init__(self):
        self.users = UserRepository()

    def _hash_password(self, password, salt=None):
        salt = salt or os.urandom(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 260000)
        return salt.hex() + "$" + digest.hex()

    def _verify_password(self, password, stored):
        try:
            salt_hex, digest_hex = stored.split("$", 1)
            calculated = self._hash_password(password, bytes.fromhex(salt_hex)).split("$", 1)[1]
            return hmac.compare_digest(calculated, digest_hex)
        except (ValueError, TypeError):
            return False

    def register(self, nombre, correo, password):
        if not nombre.strip() or "@" not in correo or len(password) < 8:
            raise ValueError("Ingrese nombre, correo y contraseña de al menos 8 caracteres")
        if self.users.find_by_email(correo.strip().lower()):
            raise ValueError("ya existe una cuenta con ese correo")
        password_hash = self._hash_password(password)
        self.users.create(nombre.strip(), correo.strip().lower(), password_hash)

    def login(self, correo, password):
        user = self.users.find_by_email(correo.strip().lower())
        if not user or not self._verify_password(password, user["password_hash"]):
            return None
        return Usuario(user["id"], user["nombre"], user["correo"], user["rol"])
