"""Interfaz de terminal rosada (tech & girly) construida con Rich."""

from __future__ import annotations

from typing import Any

from rich.align import Align
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.theme import Theme

from . import __version__
from .herramientas import registrar_observador
from .nucleo import AgenteSoha, ErrorDelAgente

TEMA = Theme({
    "rosa": "bold #EC4899",
    "rosa.suave": "#F9A8D4",
    "lila": "#C4B5FD",
    "ok": "#4ADE80",
    "error": "bold #FB7185",
    "tenue": "#D8A7C5",
})
consola = Console(theme=TEMA)

LOGO = r"""
  ███████╗ ██████╗ ██╗  ██╗ █████╗
  ██╔════╝██╔═══██╗██║  ██║██╔══██╗
  ███████╗██║   ██║███████║███████║
  ╚════██║██║   ██║██╔══██║██╔══██║
  ███████║╚██████╔╝██║  ██║██║  ██║
  ╚══════╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝
"""

DESCRIPCIONES = {
    "calcular": "Calculadora exacta y segura",
    "fecha_hora": "Fecha y hora en cualquier zona horaria",
    "clima_actual": "Clima en vivo de cualquier ciudad (Open-Meteo)",
    "resumen_wikipedia": "Resúmenes de Wikipedia con enlace",
    "convertir_divisa": "Conversión de monedas del día",
    "buscar_noticias": "Noticias recientes (NewsData.io)",
    "guardar_nota": "Guardar notas en la memoria local",
    "listar_notas": "Ver las notas guardadas",
}

EJEMPLOS = [
    "¿Qué clima hace en Santo Domingo?",
    "Convierte 100 USD a pesos dominicanos",
    "Resúmeme qué es la computación cuántica",
    "Busca noticias sobre inteligencia artificial",
    "Guarda una nota: entregar el proyecto el viernes",
]


def _mostrar_uso_herramienta(nombre: str, argumentos: dict[str, Any]) -> None:
    args = ", ".join(f"{k}={v!r}" for k, v in argumentos.items())
    consola.print(f"  [lila]⚙  usando[/] [rosa.suave]{nombre}[/][tenue]({args})[/]")


def avisar_cambio_de_modelo(modelo: str) -> None:
    consola.print(f"  [lila]↻  el modelo principal está saturado; cambio a[/] [rosa.suave]{modelo}[/]")


def mostrar_bienvenida(agente: AgenteSoha) -> None:
    logo = Text(LOGO, style="rosa")
    subtitulo = Text.from_markup(
        "[rosa.suave]✦ mini agente de IA · Python + Google Gemini ✦[/]\n"
        f"[tenue]modelo: {agente.configuracion.modelo}  ·  v{__version__}  ·  hecho con 💗 por Sohany Galán García[/]"
    )
    consola.print(Panel(Align.center(Text.assemble(logo, "\n", subtitulo)), border_style="#EC4899", padding=(0, 2)))
    consola.print("[tenue]Escribe tu pregunta o un comando: [rosa.suave]/ayuda[/] · [rosa.suave]/herramientas[/] · "
                  "[rosa.suave]/nuevo[/] · [rosa.suave]/salir[/][/]\n")


def mostrar_ayuda() -> None:
    tabla = Table(border_style="#F9A8D4", header_style="rosa", show_lines=False)
    tabla.add_column("Comando")
    tabla.add_column("Qué hace")
    tabla.add_row("/ayuda", "Muestra esta ayuda")
    tabla.add_row("/herramientas", "Lista las herramientas que el agente sabe usar")
    tabla.add_row("/ejemplos", "Ideas de preguntas para probar")
    tabla.add_row("/nuevo", "Empieza una conversación nueva")
    tabla.add_row("/salir", "Cierra el agente")
    consola.print(tabla)


def mostrar_herramientas(agente: AgenteSoha) -> None:
    tabla = Table(title="🛠  Herramientas del agente", border_style="#F9A8D4", header_style="rosa")
    tabla.add_column("Herramienta", style="rosa.suave")
    tabla.add_column("Descripción")
    for nombre in agente.herramientas:
        tabla.add_row(nombre, DESCRIPCIONES.get(nombre, ""))
    consola.print(tabla)
    if not agente.configuracion.newsdata_api_key:
        consola.print("[tenue]  (buscar_noticias necesita NEWSDATA_API_KEY en .env)[/]")


def mostrar_respuesta(texto: str) -> None:
    consola.print(Panel(Markdown(texto), title="[rosa]SOHA ✦[/]", title_align="left",
                        border_style="#F472B6", padding=(1, 2)))


def responder(agente: AgenteSoha, pregunta: str) -> bool:
    """Envía la pregunta al agente y muestra la respuesta. Devuelve False si hubo error."""
    try:
        with consola.status("[rosa.suave]pensando ✨[/]", spinner="dots", spinner_style="#EC4899"):
            texto = agente.preguntar(pregunta)
    except ErrorDelAgente as error:
        consola.print(Panel(str(error), title="[error]Ups[/]", border_style="#FB7185"))
        return False
    mostrar_respuesta(texto)
    return True


def bucle_interactivo(agente: AgenteSoha) -> None:
    registrar_observador(_mostrar_uso_herramienta)
    mostrar_bienvenida(agente)
    while True:
        try:
            pregunta = consola.input("[rosa]tú ✦ [/]").strip()
        except (EOFError, KeyboardInterrupt):
            consola.print("\n[rosa.suave]¡Hasta pronto! 💗[/]")
            return
        if not pregunta:
            continue
        comando = pregunta.lower()
        if comando in {"/salir", "/exit", "salir"}:
            consola.print("[rosa.suave]¡Hasta pronto! 💗[/]")
            return
        if comando == "/ayuda":
            mostrar_ayuda()
        elif comando == "/herramientas":
            mostrar_herramientas(agente)
        elif comando == "/ejemplos":
            for ejemplo in EJEMPLOS:
                consola.print(f"  [rosa.suave]✦[/] {ejemplo}")
        elif comando == "/nuevo":
            agente.nueva_conversacion()
            consola.print("[ok]✓ Conversación nueva. Empecemos de cero ✨[/]")
        else:
            responder(agente, pregunta)
        consola.print()


def modo_pregunta_unica(agente: AgenteSoha, pregunta: str) -> int:
    registrar_observador(_mostrar_uso_herramienta)
    return 0 if responder(agente, pregunta) else 1
