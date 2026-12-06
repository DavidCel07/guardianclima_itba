# GuardianClima ITBA

Aplicación de consola desarrollada en **Python** que permite consultar
el clima actual de distintas ciudades, guardar un historial de
consultas, consultar registros personales, visualizar estadísticas
globales y obtener recomendaciones de vestimenta mediante Inteligencia
Artificial.

## Funcionalidades

-   **Registro e inicio de sesión:** acceso mediante cuentas de usuario.
-   **Consulta meteorológica:** obtiene información actualizada de una
    ciudad mediante la API de OpenWeather.
-   **Historial personal:** permite consultar las búsquedas realizadas
    por el usuario que inició sesión, filtradas por ciudad.
-   **Estadísticas globales:** calcula la cantidad total de consultas,
    la ciudad más consultada y la temperatura promedio registrada.
-   **Recomendaciones con IA:** utiliza Google Gemini para generar
    consejos de vestimenta a partir de los datos meteorológicos.
-   **Persistencia de datos:** registra las consultas en un archivo CSV
    y también las guarda mediante las funciones de la base de datos del
    proyecto.

## Tecnologías y dependencias

-   Python 3
-   [OpenWeather API](https://openweathermap.org/api)
-   [Google Gemini API](https://ai.google.dev/)
-   `requests`
-   `google-genai`
-   `python-dotenv`
-   Módulos propios: `usuarios.py` y `base_datos.py`

## Estructura del proyecto

La aplicación principal importa y utiliza los siguientes archivos:

``` text
GuardianClima/
├── main.py
├── usuarios.py
├── base_datos.py
├── historial_global.csv       # Se crea al guardar la primera consulta
├── usuarios_simulados.csv     # Archivo utilizado por el módulo de usuarios
├── .env                       # Claves API; no debe publicarse
└── README.md
```

Los nombres de los archivos pueden variar según la organización del
repositorio. El archivo principal debe contener el código de inicio de
la aplicación y los módulos `usuarios.py` y `base_datos.py` deben estar
disponibles para que los imports funcionen.

## Requisitos previos

1.  Tener instalado Python 3.
2.  Contar con una API Key de OpenWeather.
3.  Contar con una API Key de Google Gemini.
4.  Tener los archivos del proyecto, incluidos `usuarios.py` y
    `base_datos.py`.

## Instalación

### 1. Clonar el repositorio

``` bash
git clone URL_DEL_REPOSITORIO
cd NOMBRE_DEL_REPOSITORIO
```

Reemplazá `URL_DEL_REPOSITORIO` y `NOMBRE_DEL_REPOSITORIO` por los datos
reales del repositorio.

### 2. Crear y activar un entorno virtual (opcional, recomendado)

En Windows PowerShell:

``` powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

En Linux, macOS o GitHub Codespaces:

``` bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar las dependencias

``` bash
pip install requests google-genai python-dotenv
```

## Configuración de las API Keys

La aplicación obtiene las claves desde variables de entorno mediante
`python-dotenv`.

### Ejecución local

Crear un archivo llamado `.env` en la misma carpeta que el archivo
principal y agregar:

``` env
OPENWEATHER_API_KEY=TU_CLAVE_DE_OPENWEATHER
GEMINI_API_KEY=TU_CLAVE_DE_GEMINI
```

Reemplazá los valores de ejemplo por tus claves reales. No incluyas
comillas ni espacios alrededor del signo `=`.

### GitHub Codespaces

Si se ejecuta el proyecto en Codespaces, se pueden configurar las claves
como secretos del repositorio:

1.  Abrir el repositorio en GitHub.
2.  Ir a **Settings → Secrets and variables → Codespaces**.
3.  Seleccionar **New repository secret**.
4.  Crear un secreto llamado `OPENWEATHER_API_KEY` con la clave
    correspondiente.
5.  Repetir el procedimiento con `GEMINI_API_KEY`.
6.  Reiniciar el Codespace para que las variables estén disponibles en
    el entorno.

El código también carga un archivo `.env` si existe. En la versión
actual se utiliza `override=True`, por lo que los valores del archivo
`.env` pueden sobrescribir variables de entorno ya existentes. Si se
utilizan secretos de Codespaces y no se necesita un `.env`, conviene
cambiarlo a `override=False`.

**Seguridad:** nunca publiques las claves API ni subas el archivo `.env`
al repositorio. Agregá estas entradas a `.gitignore`:

``` gitignore
.env
.venv/
__pycache__/
```

Si una clave se publica accidentalmente, revocala y generá una nueva
desde el proveedor correspondiente.

## Ejecución

Desde la terminal, ubicarse en la carpeta del proyecto y ejecutar el
archivo principal. Por ejemplo:

``` bash
python main.py
```

En algunos entornos puede ser necesario utilizar:

``` bash
python3 main.py
```

Al iniciar, la aplicación inicializa la base de datos mediante
`inicializar_base_datos()` y muestra el menú de acceso.

## Guía de uso

### Menú de acceso

Permite iniciar sesión con una cuenta existente, registrar un usuario
nuevo o salir de la aplicación.

### Menú principal

1.  **Consultar clima actual:** solicita el nombre de una ciudad,
    muestra temperatura, sensación térmica, condición climática, humedad
    y viento, y guarda la consulta.
2.  **Ver historial personal:** muestra las consultas del usuario actual
    para la ciudad indicada.
3.  **Estadísticas globales:** informa la cantidad total de consultas,
    la ciudad más consultada y la temperatura promedio registrada.
4.  **¿Cómo me visto hoy?:** realiza una consulta meteorológica y
    solicita a Gemini un consejo breve de vestimenta basado en los datos
    registrados.
5.  **Acerca de:** presenta información general, guía de uso y datos del
    equipo.
6.  **Cerrar sesión:** vuelve al menú de acceso.

## Archivos de datos

-   `historial_global.csv`: almacena el usuario, la ciudad, la fecha y
    hora, la temperatura, la condición climática, la humedad y la
    velocidad del viento de cada consulta.
-   `usuarios_simulados.csv`: archivo mencionado por el módulo de
    usuarios para almacenar datos de las cuentas.
-   **Base de datos:** el módulo `base_datos.py` inicializa la base y
    guarda cada consulta mediante `inicializar_base_datos()` y
    `guardar_consulta_en_base()`. El motor y la ubicación concretos
    dependen de la implementación de ese módulo.

## Servicios externos y manejo de errores

La consulta meteorológica utiliza el endpoint de OpenWeather para
obtener las condiciones actuales. El programa contempla, entre otros,
errores de autenticación, ciudad no encontrada y problemas de conexión.

La generación de recomendaciones utiliza Google Gemini. Si la API no
devuelve texto o se produce un error, la aplicación informa que no pudo
generar el consejo.

Para utilizar ambas funciones es necesario que las claves API sean
válidas y que el entorno tenga conexión a Internet.

## Equipo de desarrollo

**GuardianClima ITBA**

-   Celso David Manuel
-   Guerra Julián
-   Romero Dominguez Braulio Emilio
-   Villegas Gonzalez Alejandro Daniel

------------------------------------------------------------------------

Proyecto académico desarrollado con Python.
