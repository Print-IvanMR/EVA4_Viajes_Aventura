from config.database import Database

class CatalogRepository:
    def __init__(self):
        self.db = Database()

    def destinations(self):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT id, nombre, pais, descripcion, costo, activo
                FROM destinos
                ORDER BY id
            """)
            return cur.fetchall()
        finally:
            conn.close()

    def add_destination(self, nombre, pais, descripcion, costo):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO destinos (nombre, pais, descripcion, costo) VALUES (%s, %s, %s, %s)",
                (nombre, pais, descripcion, costo)
            )
            conn.commit()
        finally:
            conn.close()

    def update_destination(self, destino_id, nombre, pais, descripcion, costo):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            cur.execute(
                "UPDATE destinos SET nombre=%s, pais=%s, descripcion=%s, costo=%s WHERE id=%s",
                (nombre, pais, descripcion, costo, destino_id)
            )
            conn.commit()
        finally:
            conn.close()

    def delete_destination(self, destino_id):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM destinos WHERE id=%s", (destino_id,))
            conn.commit()
        finally:
            conn.close()

    def packages(self):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT p.id, p.nombre, p.fecha_inicio, p.fecha_fin,
                       p.precio, p.cupos,
                       GROUP_CONCAT(d.nombre SEPARATOR ', ')
                FROM paquetes p
                LEFT JOIN paquete_destinos pd ON p.id = pd.paquete_id
                LEFT JOIN destinos d ON d.id = pd.destino_id
                GROUP BY p.id
                ORDER BY p.id
            """)
            return cur.fetchall()
        finally:
            conn.close()

    def destination_ids(self, package_id):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT destino_id FROM paquete_destinos WHERE paquete_id=%s",
                (package_id,)
            )
            return [row[0] for row in cur.fetchall()]
        finally:
            conn.close()

    def _calculate_price(self, cur, destino_ids):
        if not destino_ids:
            raise ValueError("Debe seleccionar al menos un destino.")

        placeholders = ", ".join(["%s"] * len(destino_ids))
        cur.execute(
            f"SELECT id, costo, activo FROM destinos WHERE id IN ({placeholders})",
            tuple(destino_ids)
        )

        destinations = cur.fetchall()

        if len(destinations) != len(set(destino_ids)):
            raise ValueError("Uno o más destinos no existen.")

        total = 0
        for destination in destinations:
            if not destination[2]:
                raise ValueError("No se pueden utilizar destinos inactivos.")
            total += destination[1]

        return total

    def add_package(self, nombre, inicio, fin, precio, cupos, destino_ids):
        conn = self.db.connect()
        try:
            conn.start_transaction()
            cur = conn.cursor()

            precio = self._calculate_price(cur, destino_ids)

            cur.execute(
                """
                INSERT INTO paquetes
                (nombre, fecha_inicio, fecha_fin, precio, cupos)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (nombre, inicio, fin, precio, cupos)
            )

            package_id = cur.lastrowid

            for destino_id in destino_ids:
                cur.execute(
                    "INSERT INTO paquete_destinos (paquete_id, destino_id) VALUES (%s, %s)",
                    (package_id, destino_id)
                )

            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def update_package(self, package_id, nombre, inicio, fin, precio, cupos, destino_ids):
        conn = self.db.connect()
        try:
            conn.start_transaction()
            cur = conn.cursor()

            precio = self._calculate_price(cur, destino_ids)

            cur.execute(
                """
                UPDATE paquetes
                SET nombre=%s, fecha_inicio=%s, fecha_fin=%s,
                    precio=%s, cupos=%s
                WHERE id=%s
                """,
                (nombre, inicio, fin, precio, cupos, package_id)
            )

            cur.execute(
                "DELETE FROM paquete_destinos WHERE paquete_id=%s",
                (package_id,)
            )

            for destino_id in destino_ids:
                cur.execute(
                    "INSERT INTO paquete_destinos (paquete_id, destino_id) VALUES (%s, %s)",
                    (package_id, destino_id)
                )

            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def delete_package(self, package_id):
        conn = self.db.connect()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM paquetes WHERE id=%s", (package_id,))
            conn.commit()
        finally:
            conn.close()
