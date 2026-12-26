"""Validación de cédula y RUC de Ecuador."""

from django.core.exceptions import ValidationError

PROVINCIAS = {*range(1, 25), 30}  # 30: ecuatorianos registrados en el exterior


def cedula_valida(cedula):
    """Comprueba provincia, tercer dígito y dígito verificador (módulo 10)."""
    if len(cedula) != 10 or not (cedula.isascii() and cedula.isdigit()):
        return False
    if int(cedula[:2]) not in PROVINCIAS or int(cedula[2]) > 5:
        return False
    suma = 0
    for posicion, digito in enumerate(map(int, cedula[:9])):
        if posicion % 2 == 0:
            digito *= 2
            if digito > 9:
                digito -= 9
        suma += digito
    return (10 - suma % 10) % 10 == int(cedula[9])


def ruc_valido(ruc):
    """Persona natural: cédula + establecimiento. Sociedades: solo se revisa la estructura,
    porque el SRI ya emite números que no cumplen el antiguo dígito verificador."""
    if len(ruc) != 13 or not (ruc.isascii() and ruc.isdigit()) or ruc.endswith("000"):
        return False
    if int(ruc[2]) <= 5:
        return cedula_valida(ruc[:10])
    return int(ruc[:2]) in PROVINCIAS and ruc[2] in "69"


def validar_identificacion(valor):
    if not (cedula_valida(valor) or ruc_valido(valor)):
        raise ValidationError("Ingresa una cédula (10 dígitos) o un RUC (13 dígitos) válido.")
