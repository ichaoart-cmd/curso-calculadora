import re
from dataclasses import dataclass
from decimal import Decimal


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


def leer_importe(mensaje):
    """Pide un importe en formato español hasta que sea válido."""
    while True:
        texto = input(mensaje).strip()
        if PATRON_IMPORTE.fullmatch(texto):
            return Decimal(texto.replace(".", "").replace(",", "."))
        if texto.startswith("-"):
            print("El importe no puede ser negativo. Ejemplo: 1.200,50")
        else:
            print("Importe no válido. Escríbelo así: 1.200,50")


def leer_entero_en_rango(mensaje, minimo, maximo):
    """Pide un número entero entre minimo y maximo, ambos incluidos."""
    while True:
        texto = input(mensaje).strip()
        if re.fullmatch(r"\d+", texto, re.ASCII) and minimo <= int(texto) <= maximo:
            return int(texto)
        print(f"Escribe un número entero entre {minimo} y {maximo}.")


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


def calcular_rentabilidad(precio_compra, alquiler_mensual, gastos_anuales=0):
    """Calcula la rentabilidad neta anual de un piso, en porcentaje.

    Args:
        precio_compra: Precio de compra del piso en euros (mayor que 0).
        alquiler_mensual: Alquiler mensual en euros.
        gastos_anuales: Gastos anuales en euros (por ejemplo, comunidad,
            IBI y mantenimiento). Por defecto, 0.

    Returns:
        Rentabilidad neta anual como porcentaje.
    """
    if precio_compra <= 0:
        raise ValueError("El precio de compra debe ser mayor que 0.")
    if alquiler_mensual < 0 or gastos_anuales < 0:
        raise ValueError("El alquiler y los gastos no pueden ser negativos.")

    ingresos_anuales = alquiler_mensual * 12
    beneficio_anual = ingresos_anuales - gastos_anuales
    return beneficio_anual / precio_compra * 100
