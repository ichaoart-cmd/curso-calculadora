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


if __name__ == "__main__":
    unittest.main()
