import csv
import pwinput

from base_datos import guardar_usuario_en_base


RUTA_USUARIOS = "usuarios_simulados.csv"


def limpiar_pantalla():
    print("\033[2J\033[H", end="")


def validar_contrasena(contrasena):
    incumplidas = []
    tiene_mayuscula = False
    tiene_minuscula = False
    tiene_simbolo = False
    tiene_numero = False

    for caracter in contrasena:
        if caracter.isupper():
            tiene_mayuscula = True
        if caracter.islower():
            tiene_minuscula = True
        if caracter in "!@#$%&*?":
            tiene_simbolo = True
        if caracter.isdigit():
            tiene_numero = True

    if len(contrasena) < 8:
        incumplidas.append("tener al menos 8 caracteres")
    if not tiene_mayuscula:
        incumplidas.append("incluir una letra mayúscula")
    if not tiene_minuscula:
        incumplidas.append("incluir una letra minúscula")
    if not tiene_simbolo:
        incumplidas.append("incluir un símbolo especial")
    if not tiene_numero:
        incumplidas.append("incluir un número")

    return incumplidas


def leer_usuarios():
    usuarios = {}
    try:
        with open(RUTA_USUARIOS, "r", newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            for fila in lector:
                usuarios[fila["username"]] = fila["password_simulada"]
    except FileNotFoundError:
        return usuarios

    return usuarios


def guardar_usuario(username, contrasena):
    usuarios = leer_usuarios()
    if len(usuarios) == 0:
        modo = "w"
    else:
        modo = "a"

    with open(RUTA_USUARIOS, modo, newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(
            archivo,
            fieldnames=("username", "password_simulada"),
        )
        if len(usuarios) == 0:
            escritor.writeheader()
        escritor.writerow(
            {"username": username, "password_simulada": contrasena}
        )
    guardar_usuario_en_base(username, contrasena)


def iniciar_sesion():
    while True:
        limpiar_pantalla()
        username = input("Nombre de usuario: ").strip()
        contrasena = pwinput.pwinput("Ingrese su contraseña: ", mask="*")
        usuarios = leer_usuarios()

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


def registrar_usuario():
    limpiar_pantalla()
    while True:
        username = input("Nuevo nombre de usuario: ").strip()
        if not username:
            print("El nombre de usuario no puede estar vacío.")
            continue
        if username in leer_usuarios():
            print("Ese nombre de usuario ya existe. Elige otro.")
            continue
        break

    while True:
        contrasena = pwinput.pwinput("Nueva contraseña: ", mask="*")
        incumplidas = validar_contrasena(contrasena)
        if len(incumplidas) == 0:
            break

        print("Tu contraseña no cumple con:")
        for regla in incumplidas:
            print("- " + regla)
        print(
            "Para hacerla más robusta, usa al menos 8 caracteres, "
            "mayúsculas, minúsculas, números y un símbolo como !@#$%&*?."
        )

    guardar_usuario(username, contrasena)
    print("Registro exitoso. Has iniciado sesión.")
    return username


def menu_acceso():
    while True:
        limpiar_pantalla()
        print("\n=== Menú de acceso ===")
        print("1. Iniciar sesión")
        print("2. Registrar nuevo usuario")
        print("3. Salir")
        opcion = input("Selecciona una opción: ").strip()

        if opcion == "1":
            username = iniciar_sesion()
            if username is not None:
                return username
        elif opcion == "2":
            return registrar_usuario()
        elif opcion == "3":
            return None
        else:
            print("Opción inválida. Elige 1, 2 o 3.")
            input("Presiona Enter para volver al menú.")
