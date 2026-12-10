from config.database import Database

class ReservationRepository:
    def __init__(self):
        self.db = Database()

    def available_packages(self):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT id, nombre, fecha_inicio, fecha_fin, precio, cupos
                FROM paquetes WHERE activo = TRUE AND cupos > 0 ORDER BY id
            """)
            return cur.fetchall()
        finally:
            conn.close()

    def create(self, usuario_id, paquete_id, cantidad):
        conn = self.db.connect()
        try:
            conn.start_transaction()
            cur = conn.cursor()
            cur.execute(
                "SELECT precio, cupos FROM paquetes WHERE id=%s AND activo=TRUE FOR UPDATE",
                (paquete_id,)
            )
            package = cur.fetchone()
            if not package or package[1] < cantidad:
                raise ValueError("No hay suficientes cupos disponibles.")
            total = package[0] * cantidad
            cur.execute("""
                INSERT INTO reservas (usuario_id, paquete_id, cantidad_personas, total)
                VALUES (%s, %s, %s, %s)
            """, (usuario_id, paquete_id, cantidad, total))
            cur.execute(
                "UPDATE paquetes SET cupos = cupos - %s WHERE id=%s",
                (cantidad, paquete_id)
            )
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def history(self, usuario_id, is_admin=False):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            sql = """
                SELECT r.id, u.nombre, p.nombre, r.fecha_reserva,
                       r.cantidad_personas, r.total, r.estado
                FROM reservas r
                JOIN usuarios u ON r.usuario_id=u.id
                JOIN paquetes p ON r.paquete_id=p.id
            """
            params = ()
            if not is_admin:
                sql += " WHERE r.usuario_id=%s"
                params = (usuario_id,)
            sql += " ORDER BY r.id DESC"
            cur.execute(sql, params)
            return cur.fetchall()
        finally:
            conn.close()
