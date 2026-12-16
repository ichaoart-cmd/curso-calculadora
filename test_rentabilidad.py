"""Una prueba por cada caso de prueba y caso raro de specs/rentabilidad.md."""

from dataclasses import replace
from decimal import ROUND_HALF_UP, Decimal as D
from unittest.mock import patch

import pytest

import rentabilidad as r


# Un piso con todo a 0 salvo el precio. Cada prueba cambia solo lo que le importa.
PISO = r.DatosPiso(
    precio=D(100000), impuestos_compra=D(0), reformas=D(0), muebles=D(0),
    broker=D(0), inmobiliaria=D(0), alquiler_mensual=D(0), meses_vacios=0,
    seguro_hogar=D(0), seguro_alquiler=D(0), ibi=D(0), comunidad=D(0),
    mantenimiento=D(0), gestion=D(0), otros_gastos=D(0),
    cuota_hipoteca=D(0), cuotas_al_anio=0,
)


def calcular(**cambios):
    return r.calcular_rentabilidad(replace(PISO, **cambios))


def dos_decimales(valor):
    return valor.quantize(D("0.01"), rounding=ROUND_HALF_UP)


# --- Casos de prueba con números ---

def test_caso_1_rentabilidad_positiva_sin_hipoteca():
    res = calcular(
        precio=D(160000), impuestos_compra=D(16000), reformas=D(4000),
        alquiler_mensual=D(1200), seguro_hogar=D(200), seguro_alquiler=D(250),
        ibi=D(600), comunidad=D(900), mantenimiento=D(500), gestion=D(400),
        otros_gastos=D(150),
    )
    assert res.inversion_total == 180000
    assert res.ingresos_posibles == 14400
    assert res.ingresos_estimados == 14400
    assert res.gastos_recurrentes == 3000
    assert res.gastos_totales == 3000
    assert res.resultado_neto_anual == 11400
    assert res.flujo_mensual_medio == 950
    assert dos_decimales(res.rentabilidad_porcentaje) == D("6.33")


def test_caso_2_mes_vacio_e_hipoteca_reducen_el_flujo():
    res = calcular(
        precio=D(150000), impuestos_compra=D(15000), reformas=D(10000),
        muebles=D(3000), broker=D(1500), inmobiliaria=D(3000),
        alquiler_mensual=D(1000), meses_vacios=1, seguro_hogar=D(200),
        seguro_alquiler=D(250), ibi=D(600), comunidad=D(900),
        mantenimiento=D(500), gestion=D(600), otros_gastos=D(100),
        cuota_hipoteca=D(700), cuotas_al_anio=12,
    )
    assert res.inversion_total == 182500
    assert res.ingresos_posibles == 12000
    assert res.ingresos_estimados == 11000
    assert res.gastos_recurrentes == 3150
    assert res.gasto_hipotecario == 8400
    assert res.gastos_totales == 11550
    assert res.resultado_neto_anual == -550
    assert dos_decimales(res.flujo_mensual_medio) == D("-45.83")
    assert dos_decimales(res.rentabilidad_porcentaje) == D("-0.30")


def test_caso_3_sin_meses_ocupados():
    res = calcular(
        precio=D(90000), reformas=D(10000), alquiler_mensual=D(900),
        meses_vacios=12, otros_gastos=D(1000),
    )
    assert res.inversion_total == 100000
    assert res.ingresos_posibles == 10800
    assert res.ingresos_estimados == 0
    assert res.resultado_neto_anual == -1000
    assert dos_decimales(res.flujo_mensual_medio) == D("-83.33")
    assert dos_decimales(res.rentabilidad_porcentaje) == D("-1.00")


# --- Casos raros ---

def test_raro_cero_meses_vacios():
    res = calcular(alquiler_mensual=D(800), meses_vacios=0)
    assert res.ingresos_estimados == 800 * 12


def test_raro_doce_meses_vacios():
    res = calcular(alquiler_mensual=D(800), meses_vacios=12)
    assert res.ingresos_estimados == 0
    texto = r.formatear_resultado(res)
    assert "Ingresos brutos posibles: 9.600,00 €" in texto
    assert "Ingresos estimados: 0,00 €" in texto


def test_raro_sin_hipoteca():
    res = calcular(cuota_hipoteca=D(0), cuotas_al_anio=0)
    assert res.gasto_hipotecario == 0


def test_raro_resultado_exactamente_cero():
    res = calcular(alquiler_mensual=D(100), otros_gastos=D(1200))
    assert res.resultado_neto_anual == 0
    assert res.flujo_mensual_medio == 0
    assert res.rentabilidad_porcentaje == 0


def test_raro_gastos_mayores_que_ingresos():
    res = calcular(alquiler_mensual=D(100), otros_gastos=D(2400))
    assert res.resultado_neto_anual == -1200
    assert res.flujo_mensual_medio == -100
    assert res.rentabilidad_porcentaje == D("-1.2")


@pytest.mark.parametrize(
    "posicion, malo, nombre_del_dato",
    [
        (6, "", "alquiler"),
        (6, "hola", "alquiler"),
        (6, "-500", "alquiler"),
        (7, "13", "meses vacíos"),
        (16, "13", "cuotas"),
    ],
    ids=["vacio", "texto", "negativo", "meses-fuera-de-rango", "cuotas-fuera-de-rango"],
)
def test_raro_entrada_invalida(posicion, malo, nombre_del_dato):
    validas = ["100.000"] + ["0"] * 16
    respuestas = validas[:posicion] + [malo] + validas[posicion:]
    with patch("builtins.input", side_effect=respuestas) as preguntas, \
         patch("builtins.print") as mensajes:
        r.pedir_datos()

    # Vuelve a solicitarlo: una pregunta más de las 17.
    assert preguntas.call_count == 18
    # Indica qué dato es inválido: algún mensaje de error lo nombra.
    avisos = [
        str(m.args[0]).lower() for m in mensajes.call_args_list
        if m.args and not str(m.args[0]).startswith("---")
    ]
    assert any(nombre_del_dato in aviso for aviso in avisos), avisos


def test_raro_inversion_total_cero():
    with pytest.raises(ValueError, match="no se puede calcular la rentabilidad. Revisa"):
        calcular(precio=D(0))
