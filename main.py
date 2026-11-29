"""Punto de entrada de SOHA Agent.

Uso:
    python main.py                         # chat interactivo
    python main.py -p "¿Qué hora es en Tokio?"   # una sola pregunta
    python main.py --modelo gemini-3.5-flash  # elegir otro modelo
"""

from __future__ import annotations

import argparse
import sys

from agente.config import ErrorDeConfiguracion, cargar_configuracion
from agente.interfaz import avisar_cambio_de_modelo, bucle_interactivo, consola, modo_pregunta_unica
from agente.nucleo import AgenteSoha


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    parser = argparse.ArgumentParser(description="SOHA Agent — mini agente de IA con Google Gemini")
    parser.add_argument("-p", "--pregunta", help="Hace una sola pregunta y termina")
    parser.add_argument("-m", "--modelo", help="Modelo de Gemini a usar (por defecto el de .env)")
    args = parser.parse_args()

    try:
        configuracion = cargar_configuracion(args.modelo)
    except ErrorDeConfiguracion as error:
        consola.print(f"[error]⚠ {error}[/]")
        return 1

    agente = AgenteSoha(configuracion, al_cambiar_modelo=avisar_cambio_de_modelo)
    if args.pregunta:
        return modo_pregunta_unica(agente, args.pregunta)
    bucle_interactivo(agente)
    return 0


if __name__ == "__main__":
    sys.exit(main())
