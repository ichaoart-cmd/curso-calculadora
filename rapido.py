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
