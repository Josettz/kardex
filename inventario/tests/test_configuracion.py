"""Comprueba la configuración de producción en un proceso aparte, con su propio entorno."""

import json
import os
import subprocess
import sys

from django.conf import settings

CLAVE = "clave-de-prueba-larga-y-variada-0123456789-abcdefghijklmnopqrstuvwxyz"
AJUSTES = ["SECURE_HSTS_SECONDS", "SECURE_HSTS_INCLUDE_SUBDOMAINS", "SECURE_SSL_REDIRECT"]


def ejecutar(*args, **entorno):
    limpio = {k: v for k, v in os.environ.items() if not k.startswith(("HSTS_", "HTTPS_"))}
    return subprocess.run(
        [sys.executable, *args],
        cwd=settings.BASE_DIR,
        env={**limpio, "DEBUG": "false", "SECRET_KEY": CLAVE, **entorno},
        capture_output=True,
        text=True,
        timeout=60,
    )


def leer_ajustes(**entorno):
    codigo = (
        "import json; from config import settings as s; "
        f"print(json.dumps([getattr(s, n) for n in {AJUSTES!r}]))"
    )
    resultado = ejecutar("-c", codigo, **entorno)
    assert resultado.returncode == 0, resultado.stderr
    return json.loads(resultado.stdout)


def test_produccion_activa_hsts_sin_afectar_subdominios():
    assert leer_ajustes() == [3600, False, True]


def test_hsts_queda_apagado_sin_https():
    assert leer_ajustes(HTTPS_ONLY="false", HSTS_SECONDS="31536000") == [0, False, False]


def test_check_deploy_sin_avisos():
    resultado = ejecutar(
        "manage.py",
        "check",
        "--deploy",
        "--fail-level",
        "WARNING",
        HSTS_SECONDS="31536000",
        HSTS_SUBDOMAINS="true",
        HSTS_PRELOAD="true",
    )
    assert resultado.returncode == 0, resultado.stderr
