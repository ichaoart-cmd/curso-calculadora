import re
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal


@dataclass
class DatosPiso:
    """Entradas del piso tal como las recoge pedir_datos().

    Importes en euros (Decimal). Meses y cuotas, enteros de 0 a 12.
    """

    # Inversión inicial
    precio: Decimal
    impuestos_compra: Decimal
    reformas: Decimal
    muebles: Decimal
    broker: Decimal
    inmobiliaria: Decimal

    # Alquiler
    alquiler_mensual: Decimal
    meses_vacios: int

    # Gastos recurrentes anuales
    seguro_hogar: Decimal
    seguro_alquiler: Decimal
    ibi: Decimal
    comunidad: Decimal
    mantenimiento: Decimal
    gestion: Decimal
    otros_gastos: Decimal

    # Hipoteca
    cuota_hipoteca: Decimal
    cuotas_al_anio: int


@dataclass
class ResultadoRentabilidad:
    """Magnitudes que calcula calcular_rentabilidad(), sin redondear.

    El redondeo a dos decimales se hace solo al mostrar el resultado.
    """

    inversion_total: Decimal
    ingresos_posibles: Decimal
    ingresos_estimados: Decimal
    desglose_gastos: dict[str, Decimal]
    gastos_recurrentes: Decimal
    gasto_hipotecario: Decimal
    gastos_totales: Decimal
    resultado_neto_anual: Decimal
    flujo_mensual_medio: Decimal
    rentabilidad_porcentaje: Decimal


# Parte entera (con o sin puntos de miles) y, opcional, coma con 1 o 2 decimales.
PATRON_IMPORTE = re.compile(r"(\d{1,3}(\.\d{3})+|\d+)(,\d{1,2})?", re.ASCII)


def nombre_del_dato(mensaje):
    """Saca el nombre del dato de la pregunta: 'IBI: ' -> 'IBI'."""
    return mensaje.rstrip(": ")


def leer_importe(mensaje):
    """Pide un importe en formato español hasta que sea válido."""
    while True:
        texto = input(mensaje).strip()
        if PATRON_IMPORTE.fullmatch(texto):
            return Decimal(texto.replace(".", "").replace(",", "."))
        if texto.startswith("-"):
            print(f"{nombre_del_dato(mensaje)}: el importe no puede ser negativo. Ejemplo: 1.200,50")
        else:
            print(f"{nombre_del_dato(mensaje)}: importe no válido. Escríbelo así: 1.200,50")


def leer_entero_en_rango(mensaje, minimo, maximo):
    """Pide un número entero entre minimo y maximo, ambos incluidos."""
    while True:
        texto = input(mensaje).strip()
        if re.fullmatch(r"\d+", texto, re.ASCII) and minimo <= int(texto) <= maximo:
            return int(texto)
        print(f"{nombre_del_dato(mensaje)}: escribe un número entero entre {minimo} y {maximo}.")


def pedir_datos():
    """Hace todas las preguntas por consola y devuelve un DatosPiso."""
    print("--- Inversión inicial ---")
    precio = leer_importe("Precio del piso: ")
    while precio == 0:
        print("El precio debe ser mayor que 0.")
        precio = leer_importe("Precio del piso: ")
    impuestos_compra = leer_importe("Impuestos y otros gastos de compra: ")
    reformas = leer_importe("Reformas: ")
    muebles = leer_importe("Muebles y equipamiento: ")
    broker = leer_importe("Gastos de broker: ")
    inmobiliaria = leer_importe("Gastos de inmobiliaria: ")

    print("--- Alquiler ---")
    alquiler_mensual = leer_importe("Alquiler mensual previsto: ")
    meses_vacios = leer_entero_en_rango("Meses vacíos al año (0-12): ", 0, 12)

    print("--- Gastos anuales (0 si no aplica) ---")
    seguro_hogar = leer_importe("Seguro de hogar: ")
    seguro_alquiler = leer_importe("Seguro de alquiler: ")
    ibi = leer_importe("IBI: ")
    comunidad = leer_importe("Comunidad: ")
    mantenimiento = leer_importe("Mantenimiento: ")
    gestion = leer_importe("Gestión: ")
    otros_gastos = leer_importe("Otros gastos: ")

    print("--- Hipoteca (0 si no hay) ---")
    cuota_hipoteca = leer_importe("Cuota mensual completa: ")
    cuotas_al_anio = leer_entero_en_rango("Cuotas pagadas al año (0-12): ", 0, 12)

    return DatosPiso(
        precio=precio,
        impuestos_compra=impuestos_compra,
        reformas=reformas,
        muebles=muebles,
        broker=broker,
        inmobiliaria=inmobiliaria,
        alquiler_mensual=alquiler_mensual,
        meses_vacios=meses_vacios,
        seguro_hogar=seguro_hogar,
        seguro_alquiler=seguro_alquiler,
        ibi=ibi,
        comunidad=comunidad,
        mantenimiento=mantenimiento,
        gestion=gestion,
        otros_gastos=otros_gastos,
        cuota_hipoteca=cuota_hipoteca,
        cuotas_al_anio=cuotas_al_anio,
    )


def calcular_rentabilidad(datos):
    """Calcula ingresos, gastos y rentabilidad de un DatosPiso, sin redondear."""
    inversion_total = (
        datos.precio + datos.impuestos_compra + datos.reformas
        + datos.muebles + datos.broker + datos.inmobiliaria
    )
    if inversion_total == 0:
        raise ValueError(
            "La inversión total es 0 y no se puede calcular la rentabilidad. "
            "Revisa el precio y los gastos de compra."
        )

    ingresos_posibles = datos.alquiler_mensual * 12
    ingresos_estimados = datos.alquiler_mensual * (12 - datos.meses_vacios)

    desglose_gastos = {
        "Seguro de hogar": datos.seguro_hogar,
        "Seguro de alquiler": datos.seguro_alquiler,
        "IBI": datos.ibi,
        "Comunidad": datos.comunidad,
        "Mantenimiento": datos.mantenimiento,
        "Gestión": datos.gestion,
        "Otros gastos": datos.otros_gastos,
    }
    gastos_recurrentes = sum(desglose_gastos.values())
    gasto_hipotecario = datos.cuota_hipoteca * datos.cuotas_al_anio
    gastos_totales = gastos_recurrentes + gasto_hipotecario

    resultado_neto_anual = ingresos_estimados - gastos_totales

    return ResultadoRentabilidad(
        inversion_total=inversion_total,
        ingresos_posibles=ingresos_posibles,
        ingresos_estimados=ingresos_estimados,
        desglose_gastos=desglose_gastos,
        gastos_recurrentes=gastos_recurrentes,
        gasto_hipotecario=gasto_hipotecario,
        gastos_totales=gastos_totales,
        resultado_neto_anual=resultado_neto_anual,
        flujo_mensual_medio=resultado_neto_anual / 12,
        rentabilidad_porcentaje=resultado_neto_anual / inversion_total * 100,
    )


def formatear_numero(valor):
    """Convierte Decimal('1200.505') en '1.200,51', redondeando como en el colegio."""
    redondeado = valor.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if redondeado == 0:
        redondeado = abs(redondeado)  # para no mostrar -0,00
    ingles = f"{redondeado:,.2f}"  # '1,200.51'
    return ingles.replace(",", "_").replace(".", ",").replace("_", ".")


def formatear_resultado(resultado):
    """Devuelve el resumen en español, listo para imprimir."""
    euros = lambda valor: f"{formatear_numero(valor)} €"
    lineas = [
        "--- Inversión ---",
        f"Inversión total inicial: {euros(resultado.inversion_total)}",
        "",
        "--- Ingresos anuales ---",
        f"Ingresos brutos posibles: {euros(resultado.ingresos_posibles)}",
        f"Ingresos estimados: {euros(resultado.ingresos_estimados)}",
        "",
        "--- Gastos anuales ---",
        f"Gastos recurrentes: {euros(resultado.gastos_recurrentes)}",
    ]
    for categoria, importe in resultado.desglose_gastos.items():
        lineas.append(f"  {categoria}: {euros(importe)}")
    lineas += [
        f"Gasto hipotecario: {euros(resultado.gasto_hipotecario)}",
        f"Gastos totales: {euros(resultado.gastos_totales)}",
        "",
        "--- Resultado ---",
        f"Resultado neto anual antes de impuestos: {euros(resultado.resultado_neto_anual)}",
        f"Flujo neto mensual medio: {euros(resultado.flujo_mensual_medio)}",
        "Rentabilidad neta anual de caja: "
        f"{formatear_numero(resultado.rentabilidad_porcentaje)} %",
    ]
    return "\n".join(lineas)


def main():
    """Pregunta los datos, calcula la rentabilidad y muestra el resumen."""
    datos = pedir_datos()
    try:
        resultado = calcular_rentabilidad(datos)
    except ValueError as error:
        print(f"Error: {error}")
        return
    print()
    print(formatear_resultado(resultado))


if __name__ == "__main__":
    main()
