"""Herramientas (function calling) que el agente puede usar por sí mismo.

Cada función tiene type hints y docstring: el SDK de Gemini los usa para
describirle al modelo qué hace la herramienta y qué argumentos necesita.
"""

from __future__ import annotations

import ast
import functools
import json
import math
import operator
import os
from datetime import datetime
from typing import Any, Callable
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

import requests

from .config import CARPETA_DATOS

TIEMPO_ESPERA = 12
CABECERAS = {"User-Agent": "SohaAgent/1.0 (proyecto academico; python-requests)"}
ARCHIVO_NOTAS = CARPETA_DATOS / "notas.json"

# Observador opcional: la interfaz lo usa para mostrar qué herramienta se está usando.
_observador: Callable[[str, dict[str, Any]], None] | None = None


def registrar_observador(funcion: Callable[[str, dict[str, Any]], None] | None) -> None:
    global _observador
    _observador = funcion


HERRAMIENTAS: list[Callable[..., Any]] = []


def herramienta(funcion: Callable[..., Any]) -> Callable[..., Any]:
    """Decorador: registra la función como herramienta y avisa a la interfaz al usarla."""

    @functools.wraps(funcion)
    def envoltura(*args: Any, **kwargs: Any) -> Any:
        if _observador:
            _observador(funcion.__name__, kwargs)
        try:
            return funcion(*args, **kwargs)
        except requests.RequestException as error:
            return {"error": f"No se pudo conectar con el servicio externo: {error.__class__.__name__}"}
        except Exception as error:  # noqa: BLE001 - el modelo debe recibir el error como dato
            return {"error": str(error)}

    HERRAMIENTAS.append(envoltura)
    return envoltura


def _get_json(url: str, params: dict[str, Any] | None = None) -> Any:
    respuesta = requests.get(url, params=params, headers=CABECERAS, timeout=TIEMPO_ESPERA)
    respuesta.raise_for_status()
    return respuesta.json()


# ─────────────────────────── 1. Calculadora segura ───────────────────────────
_OPERADORES = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}
_FUNCIONES = {
    "sqrt": math.sqrt, "raiz": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "log": math.log, "log10": math.log10, "abs": abs, "round": round, "redondear": round,
    "factorial": math.factorial,
}
_CONSTANTES = {"pi": math.pi, "e": math.e}


def _evaluar(nodo: ast.AST) -> float:
    if isinstance(nodo, ast.Expression):
        return _evaluar(nodo.body)
    if isinstance(nodo, ast.Constant) and isinstance(nodo.value, (int, float)):
        return nodo.value
    if isinstance(nodo, ast.Name) and nodo.id in _CONSTANTES:
        return _CONSTANTES[nodo.id]
    if isinstance(nodo, ast.BinOp) and type(nodo.op) in _OPERADORES:
        izquierda, derecha = _evaluar(nodo.left), _evaluar(nodo.right)
        if isinstance(nodo.op, ast.Pow) and abs(derecha) > 1000:
            raise ValueError("Exponente demasiado grande")
        return _OPERADORES[type(nodo.op)](izquierda, derecha)
    if isinstance(nodo, ast.UnaryOp) and type(nodo.op) in _OPERADORES:
        return _OPERADORES[type(nodo.op)](_evaluar(nodo.operand))
    if isinstance(nodo, ast.Call) and isinstance(nodo.func, ast.Name) and nodo.func.id in _FUNCIONES:
        return _FUNCIONES[nodo.func.id](*[_evaluar(a) for a in nodo.args])
    raise ValueError("Expresión no permitida")


@herramienta
def calcular(expresion: str) -> dict:
    """Calcula una expresión matemática de forma exacta y segura.

    Args:
        expresion: Expresión matemática, por ejemplo "(15 * 3) / 2", "sqrt(144)" o "2 ** 10".
    """
    limpia = expresion.replace("^", "**").replace("×", "*").replace("÷", "/").replace(",", ".")
    resultado = _evaluar(ast.parse(limpia, mode="eval"))
    return {"expresion": expresion, "resultado": round(resultado, 10) if isinstance(resultado, float) else resultado}


# ─────────────────────────── 2. Fecha y hora mundial ───────────────────────────
@herramienta
def fecha_hora(zona_horaria: str = "America/Santo_Domingo") -> dict:
    """Devuelve la fecha y hora actual en una zona horaria IANA.

    Args:
        zona_horaria: Zona IANA, por ejemplo "America/Santo_Domingo", "Europe/Madrid" o "Asia/Tokyo".
    """
    try:
        zona = ZoneInfo(zona_horaria)
    except ZoneInfoNotFoundError:
        return {"error": f"Zona horaria desconocida: {zona_horaria}. Usa el formato IANA, ej. Europe/Madrid."}
    ahora = datetime.now(zona)
    return {
        "zona_horaria": zona_horaria,
        "fecha": ahora.strftime("%Y-%m-%d"),
        "hora": ahora.strftime("%H:%M:%S"),
        "dia_semana_iso": ahora.isoweekday(),
        "utc_offset": ahora.strftime("%z"),
    }


# ─────────────────────────── 3. Clima actual (Open-Meteo) ───────────────────────────
_CODIGOS_CLIMA = {
    0: "despejado", 1: "mayormente despejado", 2: "parcialmente nublado", 3: "nublado",
    45: "niebla", 48: "niebla con escarcha", 51: "llovizna ligera", 53: "llovizna", 55: "llovizna intensa",
    61: "lluvia ligera", 63: "lluvia", 65: "lluvia fuerte", 71: "nieve ligera", 73: "nieve", 75: "nieve fuerte",
    80: "chubascos ligeros", 81: "chubascos", 82: "chubascos violentos", 95: "tormenta",
    96: "tormenta con granizo", 99: "tormenta fuerte con granizo",
}


@herramienta
def clima_actual(ciudad: str) -> dict:
    """Consulta el clima actual de una ciudad del mundo (temperatura, sensación, humedad y viento).

    Args:
        ciudad: Nombre de la ciudad, por ejemplo "Santo Domingo", "Madrid" o "Tokio".
    """
    geo = _get_json(
        "https://geocoding-api.open-meteo.com/v1/search",
        {"name": ciudad, "count": 1, "language": "es", "format": "json"},
    )
    if not geo.get("results"):
        return {"error": f"No encontré la ciudad '{ciudad}'."}
    lugar = geo["results"][0]
    datos = _get_json(
        "https://api.open-meteo.com/v1/forecast",
        {
            "latitude": lugar["latitude"],
            "longitude": lugar["longitude"],
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m",
            "timezone": "auto",
        },
    )
    actual = datos["current"]
    return {
        "ciudad": lugar.get("name"),
        "pais": lugar.get("country"),
        "temperatura_c": actual["temperature_2m"],
        "sensacion_termica_c": actual["apparent_temperature"],
        "humedad_pct": actual["relative_humidity_2m"],
        "viento_kmh": actual["wind_speed_10m"],
        "condicion": _CODIGOS_CLIMA.get(actual["weather_code"], "desconocida"),
        "hora_local": actual["time"],
        "fuente": "Open-Meteo",
    }


# ─────────────────────────── 4. Wikipedia ───────────────────────────
@herramienta
def resumen_wikipedia(tema: str, idioma: str = "es") -> dict:
    """Busca un tema en Wikipedia y devuelve un resumen confiable con su enlace.

    Args:
        tema: Tema a investigar, por ejemplo "Inteligencia artificial" o "Juan Pablo Duarte".
        idioma: Código de idioma de Wikipedia: "es", "en" o "fr".
    """
    idioma = idioma if idioma in {"es", "en", "fr", "pt", "it", "de"} else "es"
    base = f"https://{idioma}.wikipedia.org"
    busqueda = _get_json(f"{base}/w/api.php", {"action": "opensearch", "search": tema, "limit": 1, "format": "json"})
    if not busqueda or not busqueda[1]:
        return {"error": f"No encontré '{tema}' en Wikipedia ({idioma})."}
    titulo = busqueda[1][0]
    resumen = _get_json(f"{base}/api/rest_v1/page/summary/{requests.utils.quote(titulo.replace(' ', '_'))}")
    return {
        "titulo": resumen.get("title", titulo),
        "descripcion": resumen.get("description", ""),
        "resumen": resumen.get("extract", ""),
        "enlace": resumen.get("content_urls", {}).get("desktop", {}).get("page", f"{base}/wiki/{titulo}"),
    }


# ─────────────────────────── 5. Conversor de divisas ───────────────────────────
@herramienta
def convertir_divisa(cantidad: float, de: str, a: str) -> dict:
    """Convierte una cantidad de dinero entre dos monedas con la tasa de cambio del día.

    Args:
        cantidad: Monto a convertir, por ejemplo 100.
        de: Código ISO de la moneda de origen, por ejemplo "USD", "DOP" o "EUR".
        a: Código ISO de la moneda de destino, por ejemplo "DOP".
    """
    de, a = de.upper().strip(), a.upper().strip()
    datos = _get_json(f"https://open.er-api.com/v6/latest/{de}")
    if datos.get("result") != "success":
        return {"error": f"Moneda de origen no válida: {de}"}
    tasa = datos["rates"].get(a)
    if tasa is None:
        return {"error": f"Moneda de destino no válida: {a}"}
    return {
        "cantidad": cantidad, "de": de, "a": a, "tasa": tasa,
        "resultado": round(cantidad * tasa, 2),
        "actualizado": datos.get("time_last_update_utc"),
        "fuente": "ExchangeRate-API (open.er-api.com)",
    }


# ─────────────────────────── 6. Noticias (NewsData.io) ───────────────────────────
@herramienta
def buscar_noticias(tema: str, idioma: str = "es", cantidad: int = 5) -> dict:
    """Busca las noticias más recientes sobre un tema usando NewsData.io.

    Args:
        tema: Palabras clave, por ejemplo "inteligencia artificial" o "República Dominicana".
        idioma: Idioma de las noticias: "es", "en" o "fr".
        cantidad: Número de titulares a devolver (1 a 10).
    """
    clave = os.getenv("NEWSDATA_API_KEY", "").strip()
    if not clave or clave == "tu_clave_aqui":
        return {"error": "La herramienta de noticias necesita NEWSDATA_API_KEY en el archivo .env."}
    datos = _get_json(
        "https://newsdata.io/api/1/latest",
        {"apikey": clave, "q": tema[:100], "language": idioma if idioma in {"es", "en", "fr"} else "es"},
    )
    noticias = [
        {
            "titulo": n.get("title"),
            "fuente": n.get("source_name") or n.get("source_id"),
            "fecha": n.get("pubDate"),
            "enlace": n.get("link"),
        }
        for n in (datos.get("results") or [])[: max(1, min(int(cantidad), 10))]
    ]
    return {"tema": tema, "total": len(noticias), "noticias": noticias, "fuente": "NewsData.io"}


# ─────────────────────────── 7. Memoria de notas ───────────────────────────
def _leer_notas() -> list[dict]:
    if not ARCHIVO_NOTAS.exists():
        return []
    try:
        return json.loads(ARCHIVO_NOTAS.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []


@herramienta
def guardar_nota(texto: str) -> dict:
    """Guarda una nota o recordatorio en la memoria local del agente para recordarlo después.

    Args:
        texto: Contenido de la nota, por ejemplo "Entregar el proyecto final el viernes".
    """
    notas = _leer_notas()
    nota = {"id": len(notas) + 1, "texto": texto.strip(), "fecha": datetime.now().strftime("%Y-%m-%d %H:%M")}
    notas.append(nota)
    CARPETA_DATOS.mkdir(parents=True, exist_ok=True)
    ARCHIVO_NOTAS.write_text(json.dumps(notas, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"guardada": True, "nota": nota, "total_notas": len(notas)}


@herramienta
def listar_notas() -> dict:
    """Muestra todas las notas y recordatorios guardados en la memoria local del agente."""
    notas = _leer_notas()
    return {"total": len(notas), "notas": notas}
