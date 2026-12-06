import csv
import sqlite3


def inicializar_base_datos():
    conexion = sqlite3.connect("guardianclima.db")
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            username TEXT PRIMARY KEY,
            password_simulada TEXT
        )
    """)
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS consultas (
            id INTEGER PRIMARY KEY,
            usuario TEXT,
            ciudad TEXT,
            fecha_hora TEXT,
            temperatura REAL,
            condicion TEXT,
            humedad INTEGER,
            viento REAL
        )
    """)

    cantidad_usuarios = conexion.execute(
        "SELECT COUNT(*) FROM usuarios"
    ).fetchone()[0]
    if cantidad_usuarios == 0:
        try:
            with open("usuarios_simulados.csv", "r", newline="", encoding="utf-8-sig") as archivo:
                lector = csv.DictReader(archivo)
                for fila in lector:
                    conexion.execute(
                        "INSERT INTO usuarios VALUES (?, ?)",
                        (fila["username"], fila["password_simulada"]),
                    )
        except FileNotFoundError:
            pass

    cantidad_consultas = conexion.execute(
        "SELECT COUNT(*) FROM consultas"
    ).fetchone()[0]
    if cantidad_consultas == 0:
        try:
            with open("historial_global.csv", "r", newline="", encoding="utf-8-sig") as archivo:
                lector = csv.DictReader(archivo)
                for fila in lector:
                    conexion.execute(
                        """INSERT INTO consultas
                        (usuario, ciudad, fecha_hora, temperatura,
                         condicion, humedad, viento)
                        VALUES (?, ?, ?, ?, ?, ?, ?)""",
                        (
                            fila["NombreDeUsuario"],
                            fila["Ciudad"],
                            fila["Fecha_Hora"],
                            fila["Temperatura_C"],
                            fila["Condicion_Clima"],
                            fila["Humedad_Porcentaje"],
                            fila["Viento_kmh"],
                        ),
                    )
        except FileNotFoundError:
            pass

    conexion.commit()
    conexion.close()


def guardar_usuario_en_base(username, contrasena):
    conexion = sqlite3.connect("guardianclima.db")
    conexion.execute(
        "INSERT INTO usuarios VALUES (?, ?)",
        (username, contrasena),
    )
    conexion.commit()
    conexion.close()


def guardar_consulta_en_base(usuario, ciudad, fecha, temperatura, condicion, humedad, viento):
    conexion = sqlite3.connect("guardianclima.db")
    conexion.execute(
        """INSERT INTO consultas
        (usuario, ciudad, fecha_hora, temperatura, condicion, humedad, viento)
        VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (usuario, ciudad, fecha, temperatura, condicion, humedad, viento),
    )
    conexion.commit()
    conexion.close()
