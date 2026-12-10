class Usuario:
    def __init__(self, id, nombre, correo, rol):
        self.id = id
        self.nombre = nombre
        self.correo = correo
        self.rol = rol

class Destino:
    def __init__(self, id, nombre, pais, descripcion, costo, activo=True):
        self.id = id
        self.nombre = nombre
        self.pais = pais
        self.descripcion = descripcion
        self.costo = costo
        self.activo = activo

class PaqueteTuristico:
    def __init__(self, id, nombre, fecha_inicio, fecha_fin, precio, cupos, activo=True):
        self.id = id
        self.nombre = nombre
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.precio = precio
        self.cupos = cupos
        self.activo = activo

class Reserva:
    def __init__(self, id, usuario_id, paquete_id, cantidad_personas, total, estado):
        self.id = id
        self.usuario_id = usuario_id
        self.paquete_id = paquete_id
        self.cantidad_personas = cantidad_personas
        self.total = total
        self.estado = estado
