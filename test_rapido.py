import unittest
from decimal import Decimal
from unittest.mock import patch

import rentabilidad


class TestLeerImporte(unittest.TestCase):
    def leer(self, *respuestas):
        """Simula que se escriben esas respuestas, una tras otra."""
        with patch("builtins.input", side_effect=respuestas) as preguntas, \
             patch("builtins.print") as mensajes:
            valor = rentabilidad.leer_importe("Importe: ")
        texto = " ".join(str(m.args[0]) for m in mensajes.call_args_list)
        return valor, preguntas.call_count, texto

    def test_acepta_formato_espanol(self):
        casos = {
            "1200": "1200", "1.200": "1200", "1200,50": "1200.50",
            "1.200,50": "1200.50", "160.000": "160000", "0,5": "0.5",
            "0": "0", "  1200  ": "1200",
        }
        for escrito, esperado in casos.items():
            with self.subTest(escrito=escrito):
                valor, veces, _ = self.leer(escrito)
                self.assertEqual(valor, Decimal(esperado))
                self.assertEqual(veces, 1)

    def test_formato_invalido_vuelve_a_pedir(self):
        for escrito in ["1200.50", "12.00", "1,200.50", "1200,505", "NaN",
                        "Infinity", "1e3", "", "hola", "1200 €", "1 200"]:
            with self.subTest(escrito=escrito):
                valor, veces, texto = self.leer(escrito, "7")
                self.assertEqual(valor, Decimal("7"))
                self.assertEqual(veces, 2)
                self.assertIn("1.200,50", texto)

    def test_negativo_vuelve_a_pedir_y_lo_explica(self):
        valor, veces, texto = self.leer("-500", "500")
        self.assertEqual(valor, Decimal("500"))
        self.assertEqual(veces, 2)
        self.assertIn("negativo", texto)


class TestLeerEnteroEnRango(unittest.TestCase):
    def leer(self, *respuestas):
        with patch("builtins.input", side_effect=respuestas) as preguntas, \
             patch("builtins.print") as mensajes:
            valor = rentabilidad.leer_entero_en_rango("Meses: ", 0, 12)
        texto = " ".join(str(m.args[0]) for m in mensajes.call_args_list)
        return valor, preguntas.call_count, texto

    def test_acepta_los_limites(self):
        for escrito, esperado in {"0": 0, "12": 12, " 3 ": 3}.items():
            with self.subTest(escrito=escrito):
                self.assertEqual(self.leer(escrito)[:2], (esperado, 1))

    def test_invalido_vuelve_a_pedir(self):
        for escrito in ["13", "-1", "2,5", "2.5", "", "tres", "1_0"]:
            with self.subTest(escrito=escrito):
                valor, veces, texto = self.leer(escrito, "5")
                self.assertEqual((valor, veces), (5, 2))
                self.assertIn("entre 0 y 12", texto)


class TestPedirDatos(unittest.TestCase):
    # Caso 2 de la spec, en el orden en que se hacen las preguntas.
    RESPUESTAS = [
        "150.000", "15.000", "10.000", "3.000", "1.500", "3.000",
        "1.000", "1",
        "200", "250", "600", "900", "500", "600", "100",
        "700", "12",
    ]

    def pedir(self, respuestas):
        with patch("builtins.input", side_effect=respuestas) as preguntas, \
             patch("builtins.print") as mensajes:
            datos = rentabilidad.pedir_datos()
        texto = " ".join(str(a) for m in mensajes.call_args_list for a in m.args)
        return datos, preguntas.call_count, texto

    def test_recoge_todos_los_campos(self):
        datos, veces, _ = self.pedir(self.RESPUESTAS)
        D = Decimal
        self.assertEqual(datos, rentabilidad.DatosPiso(
            precio=D("150000"), impuestos_compra=D("15000"),
            reformas=D("10000"), muebles=D("3000"), broker=D("1500"),
            inmobiliaria=D("3000"), alquiler_mensual=D("1000"), meses_vacios=1,
            seguro_hogar=D("200"), seguro_alquiler=D("250"), ibi=D("600"),
            comunidad=D("900"), mantenimiento=D("500"), gestion=D("600"),
            otros_gastos=D("100"), cuota_hipoteca=D("700"), cuotas_al_anio=12,
        ))
        self.assertEqual(veces, 17)

    def test_precio_cero_vuelve_a_pedir(self):
        datos, veces, texto = self.pedir(["0"] + self.RESPUESTAS)
        self.assertEqual(datos.precio, Decimal("150000"))
        self.assertEqual(veces, 18)
        self.assertIn("mayor que 0", texto)


class TestCalcularRentabilidad(unittest.TestCase):
    def calcular(self, **cambios):
        """Un piso con todo a 0, salvo lo que indique cada prueba."""
        D = Decimal
        valores = dict.fromkeys([
            "precio", "impuestos_compra", "reformas", "muebles", "broker",
            "inmobiliaria", "alquiler_mensual", "seguro_hogar",
            "seguro_alquiler", "ibi", "comunidad", "mantenimiento", "gestion",
            "otros_gastos", "cuota_hipoteca",
        ], D(0))
        valores.update(meses_vacios=0, cuotas_al_anio=0)
        for campo, valor in cambios.items():
            entero = campo in ("meses_vacios", "cuotas_al_anio")
            valores[campo] = valor if entero else D(valor)
        return rentabilidad.calcular_rentabilidad(rentabilidad.DatosPiso(**valores))

    def comprobar(self, resultado, **esperados):
        for campo, esperado in esperados.items():
            with self.subTest(campo=campo):
                valor = getattr(resultado, campo).quantize(Decimal("0.01"))
                self.assertEqual(valor, Decimal(esperado))

    def test_caso_1_positivo_sin_hipoteca(self):
        r = self.calcular(
            precio=160000, impuestos_compra=16000, reformas=4000,
            alquiler_mensual=1200, seguro_hogar=200, seguro_alquiler=250,
            ibi=600, comunidad=900, mantenimiento=500, gestion=400,
            otros_gastos=150,
        )
        self.comprobar(
            r, inversion_total="180000", ingresos_posibles="14400",
            ingresos_estimados="14400", gastos_recurrentes="3000",
            gastos_totales="3000", resultado_neto_anual="11400",
            flujo_mensual_medio="950", rentabilidad_porcentaje="6.33",
        )

    def test_caso_2_mes_vacio_e_hipoteca(self):
        r = self.calcular(
            precio=150000, impuestos_compra=15000, reformas=10000,
            muebles=3000, broker=1500, inmobiliaria=3000,
            alquiler_mensual=1000, meses_vacios=1, seguro_hogar=200,
            seguro_alquiler=250, ibi=600, comunidad=900, mantenimiento=500,
            gestion=600, otros_gastos=100, cuota_hipoteca=700, cuotas_al_anio=12,
        )
        self.comprobar(
            r, inversion_total="182500", ingresos_posibles="12000",
            ingresos_estimados="11000", gastos_recurrentes="3150",
            gasto_hipotecario="8400", gastos_totales="11550",
            resultado_neto_anual="-550", flujo_mensual_medio="-45.83",
            rentabilidad_porcentaje="-0.30",
        )
        self.assertEqual(r.desglose_gastos, {
            "Seguro de hogar": 200, "Seguro de alquiler": 250, "IBI": 600,
            "Comunidad": 900, "Mantenimiento": 500, "Gestión": 600,
            "Otros gastos": 100,
        })

    def test_caso_3_sin_meses_ocupados(self):
        r = self.calcular(
            precio=90000, reformas=10000, alquiler_mensual=900,
            meses_vacios=12, otros_gastos=1000,
        )
        self.comprobar(
            r, inversion_total="100000", ingresos_posibles="10800",
            ingresos_estimados="0", resultado_neto_anual="-1000",
            flujo_mensual_medio="-83.33", rentabilidad_porcentaje="-1",
        )

    def test_resultado_exactamente_cero(self):
        r = self.calcular(precio=100000, alquiler_mensual=100, otros_gastos=1200)
        self.comprobar(
            r, resultado_neto_anual="0", flujo_mensual_medio="0",
            rentabilidad_porcentaje="0",
        )

    def test_inversion_cero_da_un_error_claro(self):
        with self.assertRaisesRegex(ValueError, "inversión total"):
            self.calcular(alquiler_mensual=900)


class TestFormatearResultado(unittest.TestCase):
    def formatear(self, **cambios):
        D = Decimal
        valores = dict(
            inversion_total=D(182500), ingresos_posibles=D(12000),
            ingresos_estimados=D(11000),
            desglose_gastos={
                "Seguro de hogar": D(200), "Seguro de alquiler": D(250),
                "IBI": D(600), "Comunidad": D(900), "Mantenimiento": D(500),
                "Gestión": D(600), "Otros gastos": D(100),
            },
            gastos_recurrentes=D(3150), gasto_hipotecario=D(8400),
            gastos_totales=D(11550), resultado_neto_anual=D(-550),
            flujo_mensual_medio=D(-550) / 12,
            rentabilidad_porcentaje=D(-550) / D(182500) * 100,
        )
        valores.update(cambios)
        return rentabilidad.formatear_resultado(
            rentabilidad.ResultadoRentabilidad(**valores)
        )

    def test_caso_2_completo(self):
        esperado = """--- Inversión ---
Inversión total inicial: 182.500,00 €

--- Ingresos anuales ---
Ingresos brutos posibles: 12.000,00 €
Ingresos estimados: 11.000,00 €

--- Gastos anuales ---
Gastos recurrentes: 3.150,00 €
  Seguro de hogar: 200,00 €
  Seguro de alquiler: 250,00 €
  IBI: 600,00 €
  Comunidad: 900,00 €
  Mantenimiento: 500,00 €
  Gestión: 600,00 €
  Otros gastos: 100,00 €
Gasto hipotecario: 8.400,00 €
Gastos totales: 11.550,00 €

--- Resultado ---
Resultado neto anual antes de impuestos: -550,00 €
Flujo neto mensual medio: -45,83 €
Rentabilidad neta anual de caja: -0,30 %"""
        self.assertEqual(self.formatear(), esperado)

    def test_redondea_como_en_el_colegio(self):
        casos = {"2.345": "2,35", "2.355": "2,36", "-2.345": "-2,35", "2.344": "2,34"}
        for exacto, mostrado in casos.items():
            with self.subTest(exacto=exacto):
                texto = self.formatear(flujo_mensual_medio=Decimal(exacto))
                self.assertIn(f"Flujo neto mensual medio: {mostrado} €", texto)

    def test_porcentaje_tambien_redondea_como_en_el_colegio(self):
        texto = self.formatear(rentabilidad_porcentaje=Decimal("6.325"))
        self.assertIn("caja: 6,33 %", texto)

    def test_sin_menos_cero(self):
        texto = self.formatear(flujo_mensual_medio=Decimal("-0.001"))
        self.assertIn("Flujo neto mensual medio: 0,00 €", texto)


class TestMain(unittest.TestCase):
    def ejecutar(self, respuestas):
        with patch("builtins.input", side_effect=respuestas), \
             patch("builtins.print") as mensajes:
            rentabilidad.main()
        return "\n".join(
            " ".join(str(a) for a in m.args) for m in mensajes.call_args_list
        )

    def test_muestra_el_resumen_al_terminar(self):
        texto = self.ejecutar(TestPedirDatos.RESPUESTAS)
        self.assertIn("Inversión total inicial: 182.500,00 €", texto)
        self.assertIn("Flujo neto mensual medio: -45,83 €", texto)
        self.assertIn("Rentabilidad neta anual de caja: -0,30 %", texto)

    def test_error_al_calcular_se_explica_sin_traceback(self):
        # pedir_datos() no deja poner precio 0, así que forzamos el error.
        error = ValueError("La inversión total es 0. Revisa el precio.")
        with patch("rentabilidad.calcular_rentabilidad", side_effect=error):
            texto = self.ejecutar(TestPedirDatos.RESPUESTAS)
        self.assertIn("Error: La inversión total es 0. Revisa el precio.", texto)
        self.assertNotIn("Traceback", texto)
        self.assertNotIn("--- Resultado ---", texto)


if __name__ == "__main__":
    unittest.main()
