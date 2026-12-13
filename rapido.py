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
