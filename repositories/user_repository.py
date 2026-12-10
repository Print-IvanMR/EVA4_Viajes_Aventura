from config.database import Database

class UserRepository:
    def __init__(self):
        self.db = Database()

    def create(self, nombre, correo, password_hash):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO usuarios (nombre, correo, password_hash) VALUES (%s, %s, %s)",
                (nombre, correo, password_hash)
            )
            conn.commit()
            return cur.lastrowid
        finally:
            conn.close()

    def find_by_email(self, correo):
        conn = self.db.connect()
        try:
            cur = conn.cursor(dictionary=True)
            cur.execute(
                "SELECT id, nombre, correo, password_hash, rol FROM usuarios WHERE correo = %s",
                (correo,)
            )
            return cur.fetchone()
        finally:
            conn.close()
