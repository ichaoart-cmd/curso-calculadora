# Plan de implementación

La especificación funcional está en [specs/rentabilidad.md](specs/rentabilidad.md). Este documento describe la estructura técnica, no vuelve a definir sus reglas.

## Archivos

- `rentabilidad.py`: programa interactivo, validación de entradas, cálculo y presentación de resultados.
- `test_rapido.py`: pruebas automatizadas de las funciones de cálculo, formato y validación.

## Funciones y estructuras en `rentabilidad.py`

- `DatosPiso`: `dataclass` para agrupar las entradas recogidas por consola.
- `ResultadoRentabilidad`: `dataclass` para transportar las magnitudes calculadas hacia el formateador.
- `leer_importe(mensaje)`: solicita un importe decimal, convierte la entrada y repite la pregunta si no se puede interpretar.
- `leer_entero_en_rango(mensaje, minimo, maximo)`: solicita un entero dentro del rango indicado y vuelve a preguntar si la entrada no es válida.
- `pedir_datos()`: guía la conversación por consola y devuelve un `DatosPiso` completo.
- `calcular_rentabilidad(datos)`: recibe los datos validados y devuelve un `ResultadoRentabilidad`; no lee ni escribe en consola.
- `formatear_resultado(resultado)`: presenta el resultado en español, con moneda y precisión de salida definidas en la especificación.
- `main()`: coordina entrada, cálculo y presentación; captura errores de datos que impidan calcular y explica cómo corregirlos.
- Bloque de entrada `if __name__ == "__main__"`: ejecuta `main()` solo al lanzar el archivo directamente.

## Librerías

Usar solo la biblioteca estándar de Python:

- `dataclasses` para las estructuras de datos.
- `decimal.Decimal` para manejar importes y cálculos monetarios sin errores típicos de coma flotante.
- `unittest` en `test_rapido.py` para las pruebas automatizadas.

No se necesitan paquetes externos ni acceso a red.