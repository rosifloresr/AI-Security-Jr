"""Validación de nombres de usuario."""

import re

MIN_LARGO = 3
MAX_LARGO = 20

RESERVADOS: frozenset[str] = frozenset(
    {"admin", "administrator", "root", "system", "null", "none"}
)

_PATRON_USERNAME = re.compile(r"^[a-zA-Z][a-zA-Z0-9_]*\Z")


class UsernameInvalido(ValueError):
    """Se lanza cuando un nombre de usuario no cumple las reglas."""


def validar_username(valor: str) -> str:
    """Valida un nombre de usuario y lo devuelve normalizado en minúsculas.

    Lanza UsernameInvalido si no cumple las reglas.
    """
    if not isinstance(valor, str):
        raise UsernameInvalido("el nombre de usuario debe ser texto")

    if len(valor) < MIN_LARGO:
        raise UsernameInvalido("el nombre de usuario es demasiado corto")

    if len(valor) > MAX_LARGO:
        raise UsernameInvalido("el nombre de usuario es demasiado largo")

    if not _PATRON_USERNAME.fullmatch(valor):
        raise UsernameInvalido(
            "el nombre de usuario debe empezar con una letra ASCII "
            "y contener solo letras, números o guion bajo"
        )

    normalizado = valor.lower()

    if normalizado in RESERVADOS:
        raise UsernameInvalido("el nombre de usuario está reservado")

    return normalizado