<div align="center">

# 💗 SOHA Agent ✦

### Mini agente de inteligencia artificial con **Python** + **Google Gemini API**

*Un asistente de terminal tech & girly que conversa contigo y **usa herramientas reales** por sí mismo:
clima en vivo, Wikipedia, divisas, noticias, calculadora, hora mundial y memoria de notas.*

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Gemini](https://img.shields.io/badge/Google-Gemini_API-8E75B2?logo=googlegemini&logoColor=white)
![Rich](https://img.shields.io/badge/UI-Rich_Terminal-EC4899)
![License](https://img.shields.io/badge/licencia-MIT-F9A8D4)

</div>

---

## 📜 Índice

1. [Descripción del proyecto](#-descripción-del-proyecto)
2. [Características](#-características)
3. [Tecnologías, librerías y dependencias](#-tecnologías-librerías-y-dependencias)
4. [Estructura de carpetas y archivos](#-estructura-de-carpetas-y-archivos)
5. [Requisitos previos](#-requisitos-previos)
6. [Cómo obtener la Gemini API Key](#-cómo-obtener-la-gemini-api-key)
7. [Instalación paso a paso](#-instalación-paso-a-paso)
8. [Configuración de la API Key](#-configuración-de-la-api-key)
9. [Cómo ejecutar el agente](#-cómo-ejecutar-el-agente)
10. [Ejemplos de uso](#-ejemplos-de-uso)
11. [¿Cómo funciona por dentro?](#-cómo-funciona-por-dentro)
12. [Solución de problemas](#-solución-de-problemas)
13. [Seguridad](#-seguridad)
14. [Autoría](#-autoría)

---

## 🧠 Descripción del proyecto

**SOHA Agent** es un *mini agente de IA* desarrollado en Python que utiliza el modelo **Gemini** de Google
como "cerebro". A diferencia de un chatbot simple, un **agente** puede **decidir por sí mismo cuándo usar
herramientas** (funciones de Python) para obtener datos reales y luego redactar una respuesta con ellos.

Por ejemplo, si preguntas *"¿Qué clima hace en Santo Domingo y cuánto son 50 dólares en pesos?"*,
el agente llama automáticamente a `clima_actual("Santo Domingo")` y a `convertir_divisa(50, "USD", "DOP")`,
y combina ambos resultados en una sola respuesta.

Proyecto académico de la asignatura de proyectos finales (Ingeniería en Sistemas y Computación).

## ✨ Características

- 💬 **Chat interactivo** en la terminal con memoria de la conversación.
- 🛠 **8 herramientas reales** con *function calling* automático de Gemini.
- 🎀 **Interfaz rosada** con Rich: logo, paneles, Markdown, spinner y aviso de cada herramienta usada.
- ⚡ **Modo pregunta única** (`-p`) para usarlo desde scripts.
- 🔐 **Claves en `.env`**, nunca dentro del código.
- 🧯 **Errores amigables** (clave inválida, límite gratuito, modelo inexistente, sin internet).
- 🔁 **Resiliente**: si Gemini está saturado (HTTP 503) o limita peticiones (429), reintenta con espera progresiva y cambia solo a un modelo de respaldo (`gemini-3.8-flash` → `3.7-flash` → `3.6-flash` → `3.5-flash` → `3.5-flash-lite` → `3.1-flash-lite`), con un tiempo máximo de 30 s por intento sin perder la conversación.

| Herramienta | ¿Qué hace? | Servicio | ¿Necesita clave? |
|---|---|---|---|
| `calcular` | Matemáticas exactas y seguras (sin `eval`) | Local | No |
| `fecha_hora` | Fecha y hora en cualquier zona horaria | Local (`zoneinfo`) | No |
| `clima_actual` | Clima en vivo de cualquier ciudad | [Open-Meteo](https://open-meteo.com/) | No |
| `resumen_wikipedia` | Resumen de un tema con enlace | [Wikipedia](https://www.wikipedia.org/) | No |
| `convertir_divisa` | Conversión de monedas del día | [ExchangeRate-API](https://www.exchangerate-api.com/) | No |
| `buscar_noticias` | Titulares recientes | [NewsData.io](https://newsdata.io/) | Sí (opcional) |
| `guardar_nota` | Guarda recordatorios en `data/notas.json` | Local | No |
| `listar_notas` | Lista los recordatorios guardados | Local | No |

## 🧰 Tecnologías, librerías y dependencias

| Tecnología | Versión | Uso en el proyecto |
|---|---|---|
| **Python** | 3.10 o superior | Lenguaje principal |
| **google-genai** | ≥ 1.0 | SDK oficial de Google para la API de Gemini (chat + function calling) |
| **python-dotenv** | ≥ 1.0 | Carga las variables del archivo `.env` |
| **rich** | ≥ 13.7 | Interfaz de terminal con colores, paneles y Markdown |
| **requests** | ≥ 2.31 | Peticiones HTTP a las APIs de las herramientas |
| **tzdata** | ≥ 2024.1 | Base de datos de zonas horarias (necesaria en Windows) |

Todas están listadas en [`requirements.txt`](requirements.txt).

## 🗂 Estructura de carpetas y archivos

```
agente-ia-gemini/
├── main.py                # Punto de entrada: argumentos de consola y arranque del agente
├── agente/                # Paquete principal del agente
│   ├── __init__.py        # Versión y autoría
│   ├── config.py          # Lee y valida el .env (GEMINI_API_KEY, GEMINI_MODEL, NEWSDATA_API_KEY)
│   ├── nucleo.py          # Clase AgenteSoha: conexión con Gemini, instrucciones y memoria del chat
│   ├── herramientas.py    # Las 8 herramientas que el agente puede usar (function calling)
│   └── interfaz.py        # Interfaz rosada de terminal con Rich (comandos, paneles, spinner)
├── data/                  # Se crea sola: memoria de notas del agente (ignorada por git)
├── requirements.txt       # Dependencias de Python
├── .env.example           # Plantilla de variables de entorno (sin claves reales)
├── .gitignore             # Evita subir .env, .venv y caché
├── INICIAR_AGENTE.bat     # Arranque con doble clic en Windows
└── README.md              # Esta documentación
```

## ✅ Requisitos previos

1. **Python 3.10+** → [python.org/downloads](https://www.python.org/downloads/)
   (en Windows marca la casilla **"Add Python to PATH"** al instalar).
   Comprueba la instalación:
   ```bash
   python --version
   ```
2. **Git** (para clonar el repositorio) → [git-scm.com](https://git-scm.com/)
3. Una **cuenta de Google** para obtener la Gemini API Key (gratis).

## 🔑 Cómo obtener la Gemini API Key

1. Entra en **[Google AI Studio → API Keys](https://aistudio.google.com/apikey)** e inicia sesión con tu cuenta de Google.
2. Acepta los términos si es tu primera vez.
3. Pulsa **"Create API key"** (Crear clave de API) y elige o crea un proyecto de Google Cloud.
4. **Copia la clave** que aparece (empieza normalmente por `AIza...`).
5. Guárdala en un lugar seguro: **no la compartas ni la subas a GitHub**.

> El plan gratuito de Gemini tiene límites por minuto y por día. Si ves el aviso de límite, espera un minuto.

*(Opcional)* Para la herramienta de noticias, crea una cuenta gratuita en
[newsdata.io](https://newsdata.io/register) y copia tu clave desde el [panel](https://newsdata.io/dashboard).

## 📦 Instalación paso a paso

```bash
# 1. Clona el repositorio
git clone https://github.com/SohanyGalan/soha-agente-ia.git
cd soha-agente-ia

# 2. Crea un entorno virtual
python -m venv .venv

# 3. Actívalo
#    Windows (PowerShell):
.venv\Scripts\Activate.ps1
#    Windows (CMD):
.venv\Scripts\activate.bat
#    macOS / Linux:
source .venv/bin/activate

# 4. Instala las dependencias
pip install -r requirements.txt
```

> Si PowerShell no deja activar el entorno, ejecuta una vez:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## ⚙ Configuración de la API Key

1. Copia la plantilla `.env.example` y renómbrala como `.env`:
   ```bash
   copy .env.example .env     # Windows
   cp .env.example .env       # macOS / Linux
   ```
2. Abre `.env` y pega tu clave:
   ```env
   GEMINI_API_KEY=AIza...tu_clave_real
   GEMINI_MODEL=gemini-3.8-flash
   NEWSDATA_API_KEY=pub_...opcional
   ```
3. Guarda el archivo. El agente lo leerá automáticamente al iniciar.

| Variable | Obligatoria | Descripción |
|---|---|---|
| `GEMINI_API_KEY` | ✅ Sí | Clave de Google AI Studio |
| `GEMINI_MODEL` | No | Modelo de Gemini (por defecto `gemini-3.8-flash`) |
| `NEWSDATA_API_KEY` | No | Activa la herramienta `buscar_noticias` |

## ▶ Cómo ejecutar el agente

Con el entorno virtual activado:

```bash
# Chat interactivo
python main.py

# Una sola pregunta (y termina)
python main.py -p "¿Qué hora es en Tokio?"

# Usar otro modelo de Gemini
python main.py --modelo gemini-3.5-flash
```

En **Windows** también puedes hacer **doble clic en `INICIAR_AGENTE.bat`**: crea el entorno virtual,
instala las dependencias, abre el `.env` si falta y arranca el agente.

### Comandos dentro del chat

| Comando | Acción |
|---|---|
| `/ayuda` | Muestra la ayuda |
| `/herramientas` | Lista las herramientas disponibles |
| `/ejemplos` | Sugerencias de preguntas |
| `/nuevo` | Empieza una conversación nueva |
| `/salir` | Cierra el agente (también `Ctrl + C`) |

## 💡 Ejemplos de uso

```
tú ✦ ¿Qué clima hace en Santo Domingo?
  ⚙  usando clima_actual(ciudad='Santo Domingo')
╭─ SOHA ✦ ───────────────────────────────────────────╮
│ En Santo Domingo hay 29 °C (sensación de 33 °C),   │
│ parcialmente nublado, humedad 74 % ✨              │
│ Fuente: Open-Meteo                                 │
╰────────────────────────────────────────────────────╯
```

Más ideas:

- *"Convierte 250 euros a pesos dominicanos"*
- *"Resúmeme quién fue Juan Pablo Duarte"*
- *"Calcula la raíz cuadrada de 1764 y multiplícala por 3"*
- *"¿Qué hora es en Madrid y en Nueva York?"*
- *"Busca noticias sobre inteligencia artificial en inglés"*
- *"Guarda una nota: estudiar para el parcial de redes"* → luego *"¿Qué notas tengo?"*

## 🔍 ¿Cómo funciona por dentro?

```
 Tú ──► interfaz.py ──► nucleo.py (AgenteSoha) ──► Gemini API
                                ▲                     │
                                │   "necesito llamar  │
                                │    clima_actual()"  ▼
                         herramientas.py ◄── function calling automático
                                │
                                └──► Open-Meteo / Wikipedia / ExchangeRate / NewsData
```

1. `main.py` carga la configuración (`config.py`) y crea un `AgenteSoha`.
2. `AgenteSoha` abre un **chat** con `client.chats.create(...)`, le pasa unas **instrucciones de sistema**
   (personalidad y reglas) y la **lista de herramientas** (funciones de Python).
3. Cuando envías un mensaje, Gemini decide si necesita una herramienta. El SDK `google-genai` ejecuta la
   función automáticamente (**automatic function calling**), le devuelve el resultado al modelo y este
   redacta la respuesta final.
4. `interfaz.py` muestra cada herramienta usada y la respuesta en Markdown.

Cada herramienta usa **type hints** y **docstrings**: el SDK los convierte en la descripción que Gemini lee
para saber qué hace cada función y qué argumentos necesita.

## 🧯 Solución de problemas

| Mensaje / síntoma | Solución |
|---|---|
| `No se encontró GEMINI_API_KEY` | Crea el archivo `.env` y pega tu clave (ver configuración). |
| `La GEMINI_API_KEY no es válida` | Copia de nuevo la clave desde AI Studio, sin espacios ni comillas. |
| `Se alcanzó el límite gratuito` | Espera un minuto; el plan gratis limita peticiones por minuto. |
| `Los modelos de Gemini están saturados` | Es alta demanda temporal de Google (503). El agente ya reintenta y usa modelos de respaldo; espera un minuto. |
| `El modelo configurado no existe` | Cambia `GEMINI_MODEL` en `.env` (por ejemplo `gemini-3.8-flash`). |
| `ModuleNotFoundError` | Activa el entorno virtual y ejecuta `pip install -r requirements.txt`. |
| `python` no se reconoce | Reinstala Python marcando **Add Python to PATH**. |

## 🔐 Seguridad

- Las claves viven **solo** en `.env`, que está en `.gitignore` y **nunca se sube** a GitHub.
- El repositorio incluye únicamente `.env.example` con valores de ejemplo.
- La calculadora no usa `eval()`: analiza la expresión con `ast` y solo permite operaciones matemáticas.

## 👩‍💻 Autoría

**Sohany Galán García** — Desarrollo Web · Ingeniería en Sistemas y Computación · República Dominicana 🇩🇴

[GitHub @SohanyGalan](https://github.com/SohanyGalan) · [LinkedIn](https://www.linkedin.com/in/sohany-gal%C3%A1n-3a9131322) · [Portafolio](https://portafolio-sohany-galan.vercel.app)

<div align="center"><sub>Hecho con 💗, Python y Gemini ✦</sub></div>
