"""Núcleo del agente: conecta Gemini con las herramientas y mantiene la conversación."""

from __future__ import annotations

import time
from datetime import datetime

from google import genai
from google.genai import errors, types

from .config import Configuracion
from .herramientas import HERRAMIENTAS

INSTRUCCIONES = """
Eres SOHA ✦, un mini agente de inteligencia artificial creado por Sohany Galán García
como proyecto académico de Ingeniería en Sistemas (República Dominicana).

Personalidad: amable, clara, tech y con un toque girly; puedes usar algún emoji ✨💗
con moderación. Responde en el idioma de la persona usuaria (español por defecto).

Reglas:
- Usa tus herramientas cuando aporten datos reales: calcular, fecha_hora, clima_actual,
  resumen_wikipedia, convertir_divisa, buscar_noticias, guardar_nota y listar_notas.
- Nunca inventes datos que una herramienta puede darte (clima, hora, tasas, noticias).
- Cuando uses datos de una herramienta, menciona la fuente brevemente.
- Si una herramienta devuelve "error", explícalo con sencillez y sugiere una alternativa.
- Respuestas breves y bien organizadas en Markdown (listas, negritas).
- La zona horaria por defecto de la usuaria es America/Santo_Domingo.
""".strip()


MODELOS_RESPALDO = ["gemini-3.8-flash", "gemini-3.5-flash", "gemini-3.1-flash-lite"]
REINTENTOS = 3


class ErrorDelAgente(Exception):
    """Error comprensible para mostrar en la interfaz."""


def _mensaje_error(error: errors.APIError) -> str:
    codigo = getattr(error, "code", None)
    if codigo in (400, 401, 403) and "API key" in str(error):
        return "La GEMINI_API_KEY no es válida. Revísala en tu archivo .env."
    if codigo == 404:
        return "El modelo configurado no existe o no está disponible. Cambia GEMINI_MODEL en .env."
    if codigo == 429:
        return "Se alcanzó el límite gratuito de Gemini. Espera un minuto y vuelve a intentarlo."
    if codigo == 503:
        return "Los modelos de Gemini están saturados en este momento (alta demanda). Espera un minuto y vuelve a intentarlo."
    if codigo and codigo >= 500:
        return "Los servidores de Gemini tienen un problema temporal. Inténtalo de nuevo."
    return f"Error de la API de Gemini ({codigo}): {error.message if hasattr(error, 'message') else error}"


class AgenteSoha:
    """Agente conversacional con memoria de chat y llamadas automáticas a herramientas."""

    def __init__(self, configuracion: Configuracion, al_cambiar_modelo=None) -> None:
        self.configuracion = configuracion
        self.cliente = genai.Client(api_key=configuracion.gemini_api_key)
        # Modelo principal + respaldos por si el principal está saturado (HTTP 503).
        self.modelos = [configuracion.modelo] + [m for m in MODELOS_RESPALDO if m != configuracion.modelo]
        self.modelo_actual = self.modelos[0]
        self.al_cambiar_modelo = al_cambiar_modelo
        self.chat = None
        self.nueva_conversacion()

    @property
    def herramientas(self) -> list[str]:
        return [h.__name__ for h in HERRAMIENTAS]

    def _crear_chat(self, modelo: str, historial=None):
        contexto = f"\nFecha local de inicio de la sesión: {datetime.now():%Y-%m-%d %H:%M}."
        return self.cliente.chats.create(
            model=modelo,
            config=types.GenerateContentConfig(
                system_instruction=INSTRUCCIONES + contexto,
                tools=HERRAMIENTAS,
                temperature=0.7,
            ),
            history=historial or [],
        )

    def nueva_conversacion(self) -> None:
        """Empieza un chat nuevo (olvida el historial de la conversación actual)."""
        self.chat = self._crear_chat(self.modelo_actual)

    def preguntar(self, mensaje: str) -> str:
        """Envía un mensaje y devuelve la respuesta final (tras usar las herramientas necesarias).

        Si Gemini está saturado (503) o limita peticiones (429), reintenta con espera
        progresiva y, si sigue fallando, cambia a un modelo de respaldo conservando el historial.
        """
        ultimo_error: errors.APIError | None = None
        for modelo in self.modelos[self.modelos.index(self.modelo_actual):]:
            if modelo != self.modelo_actual:
                historial = self.chat.get_history()
                self.modelo_actual = modelo
                self.chat = self._crear_chat(modelo, historial)
                if self.al_cambiar_modelo:
                    self.al_cambiar_modelo(modelo)
            for intento in range(REINTENTOS):
                try:
                    respuesta = self.chat.send_message(mensaje)
                    texto = (respuesta.text or "").strip()
                    return texto or "_(No obtuve una respuesta de texto. ¿Puedes reformular la pregunta?)_"
                except errors.APIError as error:
                    if getattr(error, "code", None) not in (429, 500, 503, 504):
                        raise ErrorDelAgente(_mensaje_error(error)) from error
                    ultimo_error = error
                    if intento < REINTENTOS - 1:
                        time.sleep(2 ** (intento + 1))
                except Exception as error:  # noqa: BLE001
                    raise ErrorDelAgente(f"No se pudo contactar con Gemini: {error}") from error
        raise ErrorDelAgente(_mensaje_error(ultimo_error) if ultimo_error else "Gemini no respondió.")
