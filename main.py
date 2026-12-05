import csv
from usuarios import menu_acceso, limpiar_pantalla
    
def consultar_clima(usuario_actual):
    print("\nPendiente")


def ver_historial_personal(usuario_actual):
    archivo_csv = "historial_global.csv"
    ciudad = input("Ingresá el nombre de la ciudad que querés consultar: ").strip()

    if ciudad == "":
        print("\nNo ingresaste ninguna ciudad.")
        return

    encontradas = 0

    try:
        with open(archivo_csv, "r", newline="") as archivo:
            lector = csv.DictReader(archivo)

            for fila in lector:
                if fila["NombreDeUsuario"] == usuario_actual and fila["Ciudad"].lower() == ciudad.lower():
                    if encontradas == 0:
                        print(f"\n--- Historial de {usuario_actual} en {ciudad} ---")
                    encontradas += 1
                    print(f"{fila['Fecha_Hora']} | Temp: {fila['Temperatura_C']}°C | Clima: {fila['Condicion_Clima']} | Humedad: {fila['Humedad_Porcentaje']}% | Viento: {fila['Viento_kmh']} km/h")

    except FileNotFoundError:
        print("\nTodavía no se registraron consultas.")
        return

    if encontradas == 0:
        print(f"\nNo se encontraron consultas de '{usuario_actual}' para '{ciudad}'.")
    else:
        print("----------------------------------------------------------")
    


def mostrar_estadisticas_globales():
    archivo_csv = "historial_global.csv"
    
    consultas = 0
    temperaturas = 0.0
    ciudades = {}  

    try:
        with open(archivo_csv, mode="r", newline="") as archivo:
            lector = csv.DictReader(archivo)

            for fila in lector:
                ciudad = fila["Ciudad"].strip()
                temperatura = float(fila["Temperatura_C"])
                
                consultas += 1
                temperaturas += temperatura
                
                if ciudad in ciudades:
                    ciudades[ciudad] += 1
                else:
                    ciudades[ciudad] = 1

    except FileNotFoundError:
        print("\nTodavía no existe el archivo historial_global.csv. Hacé una consulta primero.")
        return
    except Exception as error:
        print(f"\nOcurrió un error al leer el historial: {error}")
        return

    if consultas == 0:
        print("\nEl historial está vacío, no hay datos para calcular estadísticas.")
        return

    ciudad_mas_consultada = ""
    max_consultas = 0

    for ciudad, cantidad in ciudades.items():
        if cantidad > max_consultas:
            max_consultas = cantidad
            ciudad_mas_consultada = ciudad

    promedio_temp = temperaturas / consultas

    print("\nEstadísticas globales de uso")
    print(f"Total de consultas realizadas: {consultas}")
    print(f"Ciudad más consultada: {ciudad_mas_consultada} ({max_consultas} consultas)")
    print(f"Temperatura promedio registrada: {promedio_temp:.1f} °C")

def obtener_consejo_ia(usuario_actual):
    print("\nPendiente")



def mostrar_acerca_de():
    print("\nPendiente")
 
def menu_principal(usuario_actual):
    while True:
        limpiar_pantalla()
        print(f"=== GuardianClima ===")
        print(f"¿Qué buscas hacer hoy, {usuario_actual}? ")
        print("1. Consultar clima actual y guardar en historial global")
        print("2. Ver mi historial personal de consultas por ciudad")
        print("3. Estadísticas globales de uso y exportar historial completo")
        print("4. ¿Cómo me visto hoy?")
        print("5. Acerca de...")
        print("6. Cerrar sesión")

        opcion = input("Selecciona una opción (1-6): ").strip()

        if opcion == "1":
            limpiar_pantalla()
            consultar_clima(usuario_actual)
            input("\nPresioná Enter para volver al menú...")

        elif opcion == "2":
            limpiar_pantalla()
            ver_historial_personal(usuario_actual)
            input("\nPresioná Enter para volver al menú...")

        elif opcion == "3":
            limpiar_pantalla()
            mostrar_estadisticas_globales()
            input("Presioná Enter para volver al menú...")

        elif opcion == "4":
            limpiar_pantalla()
            obtener_consejo_ia(usuario_actual)
            input("\nPresioná Enter para volver al menú...")

        elif opcion == "5":
            limpiar_pantalla()
            mostrar_acerca_de()
            input("Presioná Enter para volver al menú...")

        elif opcion == "6":
            print(f"\nCerrando sesión de {usuario_actual}")
            break

        else:
            print("\nOpción inválida. Elija un número del 1 al 6.")
            input("Presioná Enter para continuar...")


def iniciar_app():
    while True:
        usuario_logueado = menu_acceso()

        if usuario_logueado is None:
            print("\nSaliendo de GuardianClima.")
            break

        menu_principal(usuario_logueado)

iniciar_app()