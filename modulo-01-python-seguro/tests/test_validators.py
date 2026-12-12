"""Tests del validador de nombres de usuario."""

from typing import Any

import pytest

from validators import (
    MAX_LARGO,
    MIN_LARGO,
    RESERVADOS,
    UsernameInvalido,
    validar_username,
)


@pytest.mark.parametrize(
    ("entrada", "esperado"),
    [
        ("Ana_99", "ana_99"),
        ("bob", "bob"),
        ("A" * MIN_LARGO, "a" * MIN_LARGO),
        ("a" * MAX_LARGO, "a" * MAX_LARGO),
    ],
)
def test_acepta_nombres_validos_y_los_normaliza(entrada: str, esperado: str) -> None:
    assert validar_username(entrada) == esperado


@pytest.mark.parametrize(
    "entrada",
    [
        "",                       # vacío
        "ab",                     # justo debajo del mínimo
        "a" * (MAX_LARGO + 1),    # justo encima del máximo
        "9lives",                 # empieza con número
        "_ana",                   # empieza con guion bajo
        "ana maria",              # espacio en el medio
        " ana",                   # espacio al inicio
        "ana\n",                  # salto de línea final (trampa del "$")
        "ana\x00bob",             # byte nulo
        "ana-maria",              # guion medio
        "ana;drop",               # carácter de inyección
        "jos\u00e9",              # "é": letra, pero no ASCII
        "\u0430na",               # "а" CIRÍLICA: se ve igual que la "a" latina
        "ana\u0663",              # dígito árabe-índico "٣": isdigit() lo acepta
        "ana\uff11",              # "１" de ancho completo
    ],
)
def test_rechaza_nombres_invalidos(entrada: str) -> None:
    with pytest.raises(UsernameInvalido):
        validar_username(entrada)


@pytest.mark.parametrize("nombre", sorted(RESERVADOS))
def test_rechaza_reservados_en_cualquier_capitalizacion(nombre: str) -> None:
    for variante in (nombre, nombre.upper(), nombre.capitalize()):
        with pytest.raises(UsernameInvalido):
            validar_username(variante)


@pytest.mark.parametrize("entrada", [None, 123, 3.14, b"ana_99", ["ana"], True])
def test_rechaza_tipos_que_no_son_texto(entrada: Any) -> None:
    with pytest.raises(UsernameInvalido):
        validar_username(entrada)


@pytest.mark.parametrize("entrada", ["<b>hola</b>", "x" * 500])
def test_el_mensaje_de_error_no_repite_la_entrada(entrada: str) -> None:
    with pytest.raises(UsernameInvalido) as info:
        validar_username(entrada)
    assert entrada not in str(info.value)


def test_username_invalido_es_un_value_error() -> None:
    assert issubclass(UsernameInvalido, ValueError)