from config.database import Database

try:
    db = Database()
    conexion = db.connect()

    print("Conectado con mysql")

    conexion.close()

except Exception as error:
    print("error al conectar")
    print(error)