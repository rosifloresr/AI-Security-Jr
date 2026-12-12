"""Demostración: una sola llamada bloqueante congela a todos los usuarios.

Se comparan tres formas de "consultar una base de datos" que tarda 1 segundo.
Mientras tanto, una tarea "latido" mide cuánto tiempo pasa sin que el event
loop pueda atender a nadie.
"""

import asyncio
import time
from collections.abc import Awaitable, Callable

PAUSA = 1.0  # segundos que tarda cada consulta simulada
INTERVALO_LATIDO = 0.1  # cada cuánto debería "despertar" el latido


async def consulta_no_bloqueante(nombre: str) -> str:
    """Espera cediendo el control: el event loop puede atender a otros."""
    await asyncio.sleep(PAUSA)
    return nombre


async def consulta_bloqueante(nombre: str) -> str:
    """MAL A PROPÓSITO: time.sleep congela todo el event loop."""
    time.sleep(PAUSA)
    return nombre


def _consulta_sincrona(nombre: str) -> str:
    """Función normal (no async) que bloquea, como una librería antigua."""
    time.sleep(PAUSA)
    return nombre


async def consulta_en_hilo(nombre: str) -> str:
    """Mitigación: el trabajo bloqueante corre en otro hilo."""
    return await asyncio.to_thread(_consulta_sincrona, nombre)


async def latido(pausas: list[float], detener: asyncio.Event) -> None:
    """Mide cuánto tarda en volver a ejecutarse cada 0.1 s.

    Si el event loop está libre, cada medición ronda los 0.1 s.
    Si algo lo bloquea, la medición crece hasta la duración del bloqueo.
    """
    anterior = time.perf_counter()
    while not detener.is_set():
        await asyncio.sleep(INTERVALO_LATIDO)
        ahora = time.perf_counter()
        pausas.append(ahora - anterior)
        anterior = ahora


async def medir(
    consulta: Callable[[str], Awaitable[str]],
) -> tuple[float, float]:
    """Lanza 3 consultas a la vez y devuelve (tiempo_total, peor_pausa)."""
    pausas: list[float] = []
    detener = asyncio.Event()

    tarea_latido = asyncio.create_task(latido(pausas, detener))
    await asyncio.sleep(0)  # cede el control para que el latido arranque

    inicio = time.perf_counter()
    await asyncio.gather(consulta("a"), consulta("b"), consulta("c"))
    total = time.perf_counter() - inicio

    detener.set()
    await tarea_latido
    return total, max(pausas, default=0.0)


async def main() -> None:
    casos: tuple[tuple[str, Callable[[str], Awaitable[str]]], ...] = (
        ("Bloqueante (time.sleep)", consulta_bloqueante),
        ("No bloqueante (await asyncio.sleep)", consulta_no_bloqueante),
        ("Bloqueante en otro hilo (to_thread)", consulta_en_hilo),
    )
    for titulo, consulta in casos:
        total, peor_pausa = await medir(consulta)
        print(f"{titulo}")
        print(f"  tiempo total de las 3 consultas: {total:.2f} s")
        print(f"  peor pausa del latido:           {peor_pausa:.2f} s\n")


if __name__ == "__main__":
    asyncio.run(main())