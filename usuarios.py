import csv
import pwinput
from pathlib import Path
from typing import Dict, List, Optional, Tuple


RUTA_USUARIOS = Path(__file__).with_name("usuarios_simulados.csv")
REGLAS_CONTRASENA = (
    ("tener al menos 8 caracteres", lambda contrasena: len(contrasena) >= 8),
    ("incluir una letra mayúscula", lambda contrasena: any(c.isupper() for c in contrasena)),
    ("incluir una letra minúscula", lambda contrasena: any(c.islower() for c in contrasena)),
    ("incluir un símbolo especial", lambda contrasena: any(c in "!@#$%&*?" for c in contrasena)),
    ("incluir un número", lambda contrasena: any(c.isdigit() for c in contrasena)),
)


def limpiar_pantalla() -> None:
    print("\033[2J\033[H", end="")


def validar_contrasena(contrasena: str) -> Tuple[bool, List[str]]:
    """Devuelve si la contraseña cumple las reglas y la lista de reglas incumplidas."""
    incumplidas = [
        descripcion
        for descripcion, regla in REGLAS_CONTRASENA
        if not regla(contrasena)
    ]
    return not incumplidas, incumplidas


def _leer_usuarios(ruta_csv: Path) -> Dict[str, str]:
    if not ruta_csv.exists() or ruta_csv.stat().st_size == 0:
        return {}

    with ruta_csv.open("r", newline="", encoding="utf-8-sig") as archivo:
        lector = csv.DictReader(archivo)
        return {
            fila["username"]: fila["password_simulada"]
            for fila in lector
        }


def _guardar_usuario(ruta_csv: Path, username: str, contrasena: str) -> None:
    escribir_encabezado = not ruta_csv.exists() or ruta_csv.stat().st_size == 0
    with ruta_csv.open("a", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(
            archivo,
            fieldnames=("username", "password_simulada"),
        )
        if escribir_encabezado:
            escritor.writeheader()
        escritor.writerow(
            {"username": username, "password_simulada": contrasena}
        )


def iniciar_sesion(ruta_csv: Path = RUTA_USUARIOS) -> Optional[str]:
    """Solicita credenciales y permite reintentar o regresar al menú de acceso."""
    while True:
        limpiar_pantalla()
        username = input("Nombre de usuario: ").strip()
        contrasena = pwinput.pwinput("Ingrese su contraseña: ", mask="*")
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


def registrar_usuario(ruta_csv: Path = RUTA_USUARIOS) -> str:
    """Registra un usuario con contraseña validada y lo autentica automáticamente."""
    limpiar_pantalla()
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
        contrasena = pwinput.pwinput("Nueva contraseña: ", mask="*")
        es_valida, incumplidas = validar_contrasena(contrasena)
        if es_valida:
            break
        print(
            "Tu contraseña no cumple con "
            + ", ".join(incumplidas)
            + ". Para hacerla más robusta, usa al menos 8 caracteres e "
            "incluye mayúsculas, minúsculas, números y símbolos como "
            "!@#$%&*?."
        )

    _guardar_usuario(ruta_csv, username, contrasena)
    print("Registro exitoso. Has iniciado sesión.")
    return username


def menu_acceso(ruta_csv: Path = RUTA_USUARIOS) -> Optional[str]:
    """Muestra el menú pre-login y devuelve el usuario al entrar al menú principal.

    Devuelve None si la persona decide salir.
    """
    while True:
        limpiar_pantalla()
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
            input("Presiona Enter para volver al menú.")
