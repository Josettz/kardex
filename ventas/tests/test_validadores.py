import pytest

from ventas.validadores import cedula_valida, ruc_valido


@pytest.mark.parametrize("valor", ["1710034065", "0926687856"])
def test_cedulas_validas(valor):
    assert cedula_valida(valor)


@pytest.mark.parametrize(
    "valor",
    [
        "1710034064",  # dígito verificador incorrecto
        "9910034065",  # provincia inexistente
        "1790034065",  # el tercer dígito no es de persona natural
        "171003406",
        "17100340a5",
        "١٧١٠٠٣٤٠٦٥",  # dígitos que no son ASCII
        "",
    ],
)
def test_cedulas_invalidas(valor):
    assert not cedula_valida(valor)


@pytest.mark.parametrize("valor", ["1710034065001", "0990000000001", "1760001550001"])
def test_ruc_validos(valor):
    assert ruc_valido(valor)


@pytest.mark.parametrize("valor", ["1710034065000", "1710034064001", "0970000000001", "1710034065"])
def test_ruc_invalidos(valor):
    assert not ruc_valido(valor)
