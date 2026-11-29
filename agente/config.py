"""Carga y valida la configuración del agente desde el archivo .env."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
CARPETA_DATOS = RAIZ / "data"

load_dotenv(RAIZ / ".env")

MODELO_POR_DEFECTO = "gemini-3.8-flash"
VALORES_DE_EJEMPLO = {"", "tu_clave_aqui", "tu_gemini_api_key_aqui"}


class ErrorDeConfiguracion(Exception):
    """Se lanza cuando falta una variable de entorno obligatoria."""


@dataclass(frozen=True)
class Configuracion:
    gemini_api_key: str
    modelo: str
    newsdata_api_key: str | None


def cargar_configuracion(modelo: str | None = None) -> Configuracion:
    """Lee las variables de entorno y devuelve la configuración del agente."""
    clave = os.getenv("GEMINI_API_KEY", "").strip()
    if clave in VALORES_DE_EJEMPLO:
        raise ErrorDeConfiguracion(
            "No se encontró GEMINI_API_KEY.\n"
            "1) Copia .env.example como .env\n"
            "2) Pega tu clave de https://aistudio.google.com/apikey\n"
            "3) Vuelve a ejecutar: python main.py"
        )

    noticias = os.getenv("NEWSDATA_API_KEY", "").strip()
    return Configuracion(
        gemini_api_key=clave,
        modelo=(modelo or os.getenv("GEMINI_MODEL", "").strip() or MODELO_POR_DEFECTO),
        newsdata_api_key=None if noticias in VALORES_DE_EJEMPLO else noticias,
    )
