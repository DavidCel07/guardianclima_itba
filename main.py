import csv
import os
from datetime import datetime
from pathlib import Path
from google import genai

import requests
from dotenv import load_dotenv

from base_datos import guardar_consulta_en_base, inicializar_base_datos
from usuarios import menu_acceso, limpiar_pantalla

load_dotenv(Path(__file__).with_name(".env"), override=True)
    
def obtener_clima_ciudad_owm(ciudad, api_key):
    base_url = "https://api.openweathermap.org/data/2.5/weather"
    parametros = {"q": ciudad, "appid": api_key, "units": "metric", "lang": "es"}
    try:
        respuesta = requests.get(base_url, params=parametros, timeout=10)
        respuesta.raise_for_status()
        return respuesta.json()
    except requests.exceptions.HTTPError:
        if respuesta.status_code == 401:
            print("Error de autenticación OWM: API Key inválida o aún no activada.")
        elif respuesta.status_code == 404:
            print(f"Error OWM: Ciudad '{ciudad}' no encontrada.")
        else:
            print(f"Error HTTP OWM: {respuesta.status_code}")
    except requests.exceptions.RequestException:
        print("Error de conexión OWM.")
    return None



def consultar_clima(usuario_actual):
    ciudad = input("Ciudad: ").strip()
    datos = obtener_clima_ciudad_owm(ciudad, os.getenv("OPENWEATHER_API_KEY"))

    if datos:
        temperatura = datos["main"]["temp"]
        descripcion = datos["weather"][0]["description"]
        humedad = datos["main"]["humidity"]
        viento = round(datos["wind"]["speed"] * 3.6, 1)
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"\n{datos['name']}: {temperatura} °C, {descripcion}")
        print(f"Sensación térmica: {datos['main']['feels_like']} °C")
        print(f"Humedad: {humedad} % - Viento: {viento} km/h")

        nuevo = not os.path.exists("historial_global.csv")
        try:
            with open("historial_global.csv", "a", newline="") as archivo:
                escritor = csv.writer(archivo)
                if nuevo:
                    escritor.writerow(["NombreDeUsuario", "Ciudad", "Fecha_Hora",
                                       "Temperatura_C", "Condicion_Clima",
                                       "Humedad_Porcentaje", "Viento_kmh"])
                escritor.writerow([usuario_actual, datos["name"], fecha,
                                   temperatura, descripcion, humedad, viento])
            guardar_consulta_en_base(
                usuario_actual,
                datos["name"],
                fecha,
                temperatura,
                descripcion,
                humedad,
                viento,
            )
            print("Consulta guardada.")
        except OSError:
            print("No se pudo guardar el historial.")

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
    

def obtener_consejo_ia(usuario_actual):
    """
    Genera un consejo de vestimenta utilizando
    los datos de la última consulta meteorológica.
    """

    try:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            print("No se encontró la API Key de Gemini.")
            return None

        # Consultar el clima y registrar los datos
        consultar_clima(usuario_actual)

        # Leer el historial meteorológico
        with open("historial_global.csv", "r", newline="", encoding="utf-8") as archivo:
            lector = csv.DictReader(archivo)
            registros = list(lector)

        # Buscar la última consulta del usuario
        ultimo_registro = None

        for fila in registros:
            if fila["NombreDeUsuario"] == usuario_actual:
                ultimo_registro = fila

        if ultimo_registro is None:
            print("No se encontraron consultas para este usuario.")
            return None

        # Extraer los datos meteorológicos
        temperatura = ultimo_registro["Temperatura_C"]
        condicion_clima = ultimo_registro["Condicion_Clima"]
        humedad = ultimo_registro["Humedad_Porcentaje"]
        viento = ultimo_registro["Viento_kmh"]

        # Crear el cliente de Gemini
        cliente = genai.Client(api_key=api_key)

        prompt = f"""
        ROL:
        Sos un asistente especializado en meteorología y recomendaciones de vestimenta.
        
        CONTEXTO:
        Tu función es ayudar al usuario a elegir qué ropa utilizar según las condiciones climáticas actuales.
        
        DATOS DE ENTRADA:
        - Temperatura: {temperatura} °C.
        - Condición climática: {condicion_clima}.
        - Viento: {viento} km/h.
        - Humedad: {humedad} %.
        
        INSTRUCCIONES:
        Analizá conjuntamente las variables meteorológicas y recomendá prendas adecuadas.
        Priorizá la comodidad y la practicidad.
        
        PARÁMETROS:
        - Temperatura de generación: 0.2.
        - Top-K: 20.
        - Top-P: 0.8.
        - Aleatoriedad: baja.
        - Longitud máxima: 100 tokens.
        
        RESTRICCIONES:
        - No inventes condiciones meteorológicas.
        - No contradigas los datos recibidos.
        - Evitá explicaciones técnicas.
        
        RESULTADO ESPERADO:
        Un consejo natural, breve y práctico, de 2 a 3 oraciones como máximo.
        """

        respuesta = cliente.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        if respuesta.text:
            return respuesta.text

        return "La IA no generó una respuesta."

    except FileNotFoundError:
        print("No se encontró el historial meteorológico.")
        return None

    except Exception as e:
        print(f"Error al generar el consejo: {e}")
        return "No se pudo generar un consejo con IA en este momento."
        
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
    """
    Genera un consejo de vestimenta utilizando
    los datos de la última consulta meteorológica.
    """

    try:
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            print("No se encontró la API Key de Gemini.")
            return None

        # Consultar el clima y registrar los datos
        consultar_clima(usuario_actual)

        # Leer el historial meteorológico
        with open("historial_global.csv", "r", newline="") as archivo:
            lector = csv.DictReader(archivo)
            registros = list(lector)

        # Buscar la última consulta del usuario
        ultimo_registro = None

        for fila in registros:
            if fila["NombreDeUsuario"] == usuario_actual:
                ultimo_registro = fila

        if ultimo_registro is None:
            print("No se encontraron consultas para este usuario.")
            return None

        # Extraer los datos meteorológicos
        temperatura = ultimo_registro["Temperatura_C"]
        condicion_clima = ultimo_registro["Condicion_Clima"]
        humedad = ultimo_registro["Humedad_Porcentaje"]
        viento = ultimo_registro["Viento_kmh"]

        # Crear el cliente de Gemini
        cliente = genai.Client(api_key=api_key)

        prompt = f"""
        ROL:
        Sos un asistente especializado en meteorología y recomendaciones de vestimenta.
        
        CONTEXTO:
        Tu función es ayudar al usuario a elegir qué ropa utilizar según las condiciones climáticas actuales.
        
        DATOS DE ENTRADA:
        - Temperatura: {temperatura} °C.
        - Condición climática: {condicion_clima}.
        - Viento: {viento} km/h.
        - Humedad: {humedad} %.
        
        INSTRUCCIONES:
        Analizá conjuntamente las variables meteorológicas y recomendá prendas adecuadas.
        Priorizá la comodidad y la practicidad.
        
        PARÁMETROS:
        - Temperatura de generación: 0.2.
        - Top-K: 20.
        - Top-P: 0.8.
        - Aleatoriedad: baja.
        - Longitud máxima: 100 tokens.
        
        RESTRICCIONES:
        - No inventes condiciones meteorológicas.
        - No contradigas los datos recibidos.
        - Evitá explicaciones técnicas.
        
        RESULTADO ESPERADO:
        Un consejo natural, breve y práctico, de 2 a 3 oraciones como máximo.
        """

        respuesta = cliente.models.generate_content(
            model="gemini-3.8-flash",
            contents=prompt
        )

        if respuesta.text:
            return respuesta.text

        return "La IA no generó una respuesta."

    except FileNotFoundError:
        print("No se encontró el historial meteorológico.")
        return None

    except Exception as e:
        print(f"Error al generar el consejo: {e}")
        return "No se pudo generar un consejo con IA en este momento."
        
        

def mostrar_acerca_de():
    print("\n=== Acerca de GuardianClima ITBA ===")
    print("GuardianClima ITBA es una aplicación de consola desarrollada en Python para consultar el clima en tiempo real, llevar un registro histórico de búsquedas, analizar estadísticas globales de uso y recibir recomendaciones de vestimenta personalizadas mediante Inteligencia Artificial.")

    print("\n--- Guía de uso ---")
    print("Menú de Acceso:")
    print("- Permite iniciar sesión con una cuenta existente, registrar un usuario nuevo o salir de la aplicación.")
    print("Menú Principal:")
    print("- Opción 1 (Consultar clima): ingresas una ciudad, la temperatura, sensación térmica, humedad y viento, y se guarda en el historial.")
    print("- Opción 2 (Historial personal): buscás tus propias consultas anteriores filtrando por el nombre de una ciudad.")
    print("- Opción 3 (Estadísticas globales): muestra el total de búsquedas de todos los usuarios, la ciudad más consultada y la temperatura promedio.")
    print("- Opción 4 (Consejo IA): genera una recomendación práctica sobre cómo vestirse según las condiciones climáticas del día.")
    print("- Opción 5 (Acerca de...): muestra esta guía e información del sistema.")
    print("- Opción 6 (Cerrar sesión): vuelve al Menú de Acceso.")

    print("\n--- Funcionamiento interno ---")
    print(" 1. Usuarios y seguridad:")
    print("Al registrar una cuenta se verifica que el usuario no exista y que la contraseña tenga al menos 8 caracteres, mayúsculas, minúsculas, números y símbolos. Los datos se guardan en 'usuarios_simulados.csv' en texto como simulación.") 
    print("En un entorno real, las contraseñas nunca se almacenan visibles: se protegen con funciones de hashing como bcrypt.")
    print(" 2. Clima e historial:")
    print("La app consulta la API de OpenWeatherMap, extrae las condiciones climáticas y los agrega al archivo 'historial_global.csv'.")
    print(" 3. Estadísticas y gráficos:")
    print("Se utiliza 'historial_global.csv' para calcular métricas y dejar la base estructurada lista para su análisis en Excel.")
    print(" 4. Interacción con IA:")
    print("Se envían los datos meteorológicos de la consulta a una API de IA generativa para obtener el consejo.")

    print("\n--- Equipo de desarrollo ---")
    print("Grupo: Team Perry")
    print("Integrantes:")
    print("- Celso David Manuel")
    print("- Guerra Julián")
    print("- Romero Dominguez Braulio Emilio")
    print("- Villegas Gonzalez Alejandro Daniel\n")
    
 
 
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
            consejo = obtener_consejo_ia(usuario_actual)
            if consejo:
                print("\nCONSEJO DE VESTIMENTA:")
                print(consejo)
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
    inicializar_base_datos()
    while True:
        usuario_logueado = menu_acceso()

        if usuario_logueado is None:
            print("\nSaliendo de GuardianClima.")
            break

        menu_principal(usuario_logueado)

iniciar_app()
