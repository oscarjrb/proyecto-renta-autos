# Funciones de dinero que usan cotizaciones (módulo 4) y facturación (módulo 6)
from decimal import ROUND_HALF_UP, Decimal

TASA_ISV = Decimal("0.15")

UNIDADES = ["", "UNO", "DOS", "TRES", "CUATRO", "CINCO", "SEIS", "SIETE", "OCHO", "NUEVE", "DIEZ",
            "ONCE", "DOCE", "TRECE", "CATORCE", "QUINCE", "DIECISEIS", "DIECISIETE", "DIECIOCHO",
            "DIECINUEVE", "VEINTE", "VEINTIUNO", "VEINTIDOS", "VEINTITRES", "VEINTICUATRO",
            "VEINTICINCO", "VEINTISEIS", "VEINTISIETE", "VEINTIOCHO", "VEINTINUEVE"]
DECENAS = ["", "", "", "TREINTA", "CUARENTA", "CINCUENTA", "SESENTA", "SETENTA", "OCHENTA", "NOVENTA"]
CENTENAS = ["", "CIENTO", "DOSCIENTOS", "TRESCIENTOS", "CUATROCIENTOS", "QUINIENTOS",
            "SEISCIENTOS", "SETECIENTOS", "OCHOCIENTOS", "NOVECIENTOS"]


def redondear_dinero(valor):
    # Deja el monto con 2 decimales (redondeo normal: 0.005 sube)
    return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _menor_a_mil(n):
    if n == 0:
        return ""
    if n == 100:
        return "CIEN"
    centena, resto = divmod(n, 100)
    if resto < 30:
        texto = UNIDADES[resto]
    else:
        decena, unidad = divmod(resto, 10)
        texto = DECENAS[decena] + (" Y " + UNIDADES[unidad] if unidad else "")
    return (CENTENAS[centena] + " " + texto).strip()


def numero_a_letras(monto):
    # 4295.50 -> "CUATRO MIL DOSCIENTOS NOVENTA Y CINCO LEMPIRAS CON 50/100"
    monto = redondear_dinero(monto)
    entero = int(monto)
    centavos = int((monto - entero) * 100)

    millones, resto = divmod(entero, 1_000_000)
    miles, unidades = divmod(resto, 1000)
    partes = []
    if millones:
        partes.append("UN MILLON" if millones == 1 else _menor_a_mil(millones) + " MILLONES")
    if miles:
        partes.append("MIL" if miles == 1 else _menor_a_mil(miles) + " MIL")
    if unidades:
        partes.append(_menor_a_mil(unidades))
    texto = " ".join(partes) or "CERO"
    # "VEINTIUNO MIL" -> "VEINTIUN MIL" y "UNO LEMPIRAS" -> "UN LEMPIRAS"
    texto = texto.replace("UNO MIL", "UN MIL")
    if texto.endswith("UNO"):
        texto = texto[:-1]
    return f"{texto} LEMPIRAS CON {centavos:02d}/100"
