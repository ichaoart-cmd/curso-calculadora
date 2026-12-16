# Tareas de implementación

Las tareas siguen el orden recomendado. Cada tarea con código añade sus pruebas a `test_rapido.py` (con `unittest`) y no está hecha hasta que `python -m unittest` pasa. La especificación funcional está en [specs/rentabilidad.md](specs/rentabilidad.md).

1. Crear las estructuras `DatosPiso` y `ResultadoRentabilidad` en `rentabilidad.py`.
   **Hecha cuando:** ambas estructuras están definidas con campos nombrados para todas las entradas y salidas de la especificación.

2. Implementar los lectores de importes y enteros en `rentabilidad.py`.
   **Hecha cuando:** existe `test_rapido.py` y sus pruebas confirman que `1.200` se lee como 1200, `1200,50` como 1200.50, y que `1200.50`, `NaN`, un importe negativo y 13 meses se rechazan y se vuelven a pedir.

3. Implementar `pedir_datos()` en `rentabilidad.py`.
   **Hecha cuando:** una prueba con respuestas simuladas recoge todos los campos acordados y devuelve una instancia completa de `DatosPiso`.

4. Implementar `calcular_rentabilidad(datos)` en `rentabilidad.py`.
   **Hecha cuando:** recibe datos sin interacción de consola y devuelve todas las magnitudes requeridas; hay pruebas para los tres casos numéricos de la especificación, el resultado cero y resultados negativos, y pasan.

5. Implementar `formatear_resultado(resultado)` en `rentabilidad.py`.
   **Hecha cuando:** genera una salida legible en español con todos los resultados y el desglose solicitado, mostrando importes y porcentajes con dos decimales, comprobado con una prueba del caso 2.

6. Implementar `main()` y el punto de entrada del programa en `rentabilidad.py`.
   **Hecha cuando:** ejecutar `python rentabilidad.py` inicia el flujo interactivo, muestra el resumen al terminar, y una prueba confirma que comunica errores de entrada sin mostrar un traceback.

7. Revisar que `test_rapido.py` cubre toda la especificación.
   **Hecha cuando:** cada caso numérico y cada caso raro de la especificación tiene al menos una prueba.

8. Ejecutar las pruebas automatizadas.
   **Hecha cuando:** `python -m unittest` termina sin fallos.

9. Hacer una comprobación manual del programa desde consola.
   **Hecha cuando:** se completa una ejecución con datos de ejemplo y se observa el resumen con las etiquetas y formato previstos.