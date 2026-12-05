import csv
import getpass
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union


RUTA_USUARIOS = Path(__file__).with_name("usuarios_simulados.csv")
RUTA_CSV = Union[str, Path]
REGLAS_CONTRASENA = (
    ("tener al menos 8 caracteres", lambda contrasena: len(contrasena) >= 8),
    ("incluir una letra mayúscula", lambda contrasena: any(c.isupper() for c in contrasena)),
    ("incluir una letra minúscula", lambda contrasena: any(c.islower() for c in contrasena)),
    ("incluir un símbolo especial", lambda contrasena: any(c in "!@#$%&*?" for c in contrasena)),
    ("incluir un número", lambda contrasena: any(c.isdigit() for c in contrasena)),
)


def validar_contrasena(contrasena: str) -> Tuple[bool, List[str]]:
    """Devuelve si la contraseña cumple las reglas y la lista de reglas incumplidas."""
    incumplidas = [
        descripcion
        for descripcion, regla in REGLAS_CONTRASENA
        if not regla(contrasena)
    ]
    return not incumplidas, incumplidas


def _leer_usuarios(ruta_csv: RUTA_CSV) -> Dict[str, str]:
    ruta = Path(ruta_csv)
    if not ruta.exists() or ruta.stat().st_size == 0:
        return {}

    with ruta.open("r", newline="", encoding="utf-8-sig") as archivo:
        lector = csv.DictReader(archivo)
        columnas_requeridas = {"username", "password_simulada"}
        if lector.fieldnames is None or not columnas_requeridas.issubset(lector.fieldnames):
            raise ValueError(
                "El CSV de usuarios debe incluir las columnas "
                "'username' y 'password_simulada'."
            )
        return {
            fila["username"]: fila["password_simulada"]
            for fila in lector
            if fila.get("username") is not None
            and fila.get("password_simulada") is not None
        }


def _guardar_usuario(ruta_csv: RUTA_CSV, username: str, contrasena: str) -> None:
    ruta = Path(ruta_csv)
    escribir_encabezado = not ruta.exists() or ruta.stat().st_size == 0
    with ruta.open("a", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(
            archivo,
            fieldnames=("username", "password_simulada"),
        )
        if escribir_encabezado:
            escritor.writeheader()
        escritor.writerow(
            {"username": username, "password_simulada": contrasena}
        )


def iniciar_sesion(ruta_csv: RUTA_CSV = RUTA_USUARIOS) -> Optional[str]:
    """Solicita credenciales y permite reintentar o regresar al menú de acceso."""
    while True:
        username = input("Nombre de usuario: ").strip()
        contrasena = getpass.getpass("Contraseña: ")
        usuarios = _leer_usuarios(ruta_csv)

        if usuarios.get(username) == contrasena:
            print("Inicio de sesión exitoso.")
            return username

        print("Nombre de usuario o contraseña incorrectos.")
        while True:
            print("1. Reintentar")
            print("2. Volver al menú de acceso")
            opcion = input("Selecciona una opción: ").strip()
            if opcion == "1":
                break
            if opcion == "2":
                return None
            print("Opción inválida. Elige 1 o 2.")


def registrar_usuario(ruta_csv: RUTA_CSV = RUTA_USUARIOS) -> str:
    """Registra un usuario con contraseña validada y lo autentica automáticamente."""
    while True:
        username = input("Nuevo nombre de usuario: ").strip()
        if not username:
            print("El nombre de usuario no puede estar vacío.")
            continue
        if username in _leer_usuarios(ruta_csv):
            print("Ese nombre de usuario ya existe. Elige otro.")
            continue
        break

    while True:
        contrasena = getpass.getpass("Nueva contraseña: ")
        es_valida, incumplidas = validar_contrasena(contrasena)
        if es_valida:
            break
        print(
            "Tu contraseña no cumple con "
            + ", ".join(incumplidas)
            + ". Para hacerla más robusta, usa al menos 8 caracteres e "
            "incluye mayúsculas, minúsculas y números."
        )

    _guardar_usuario(ruta_csv, username, contrasena)
    print("Registro exitoso. Has iniciado sesión.")
    return username


def menu_acceso(ruta_csv: RUTA_CSV = RUTA_USUARIOS) -> Optional[str]:
    """Muestra el menú pre-login y devuelve el usuario al entrar al menú principal.

    Devuelve None si la persona decide salir.
    """
    while True:
        print("\n=== Menú de acceso ===")
        print("1. Iniciar sesión")
        print("2. Registrar nuevo usuario")
        print("3. Salir")
        opcion = input("Selecciona una opción: ").strip()

        if opcion == "1":
            username = iniciar_sesion(ruta_csv)
            if username is not None:
                return username
        elif opcion == "2":
            return registrar_usuario(ruta_csv)
        elif opcion == "3":
            return None
        else:
            print("Opción inválida. Elige 1, 2 o 3.")
