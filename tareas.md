# Tareas de implementación

Las tareas siguen el orden recomendado. La especificación funcional está en [specs/rentabilidad.md](specs/rentabilidad.md).

1. Crear las estructuras `DatosPiso` y `ResultadoRentabilidad` en `rapido.py`.
   **Hecha cuando:** ambas estructuras están definidas con campos nombrados para todas las entradas y salidas de la especificación.

2. Implementar los lectores de importes y enteros en `rapido.py`.
   **Hecha cuando:** cada lector convierte entradas válidas, vuelve a pedir una entrada inválida y no devuelve datos sin validar.

3. Implementar `pedir_datos()` en `rapido.py`.
   **Hecha cuando:** una ejecución interactiva recoge todos los campos acordados y devuelve una instancia completa de `DatosPiso`.

4. Implementar `calcular_rentabilidad(datos)` en `rapido.py`.
   **Hecha cuando:** recibe datos sin interacción de consola y devuelve todas las magnitudes requeridas; sus resultados coinciden con los tres casos numéricos de la especificación.

5. Implementar `formatear_resultado(resultado)` en `rapido.py`.
   **Hecha cuando:** genera una salida legible en español con todos los resultados y el desglose solicitado, mostrando importes y porcentajes con dos decimales.

6. Implementar `main()` y el punto de entrada del programa en `rapido.py`.
   **Hecha cuando:** ejecutar `python rapido.py` inicia el flujo interactivo, muestra el resumen al terminar y comunica errores de entrada sin mostrar un traceback.

7. Crear `test_rapido.py` con pruebas unitarias usando `unittest`.
   **Hecha cuando:** hay pruebas para los tres casos numéricos de la especificación, el resultado cero, resultados negativos y entradas fuera de rango.

8. Ejecutar las pruebas automatizadas.
   **Hecha cuando:** `python -m unittest` termina sin fallos.

9. Hacer una comprobación manual del programa desde consola.
   **Hecha cuando:** se completa una ejecución con datos de ejemplo y se observa el resumen con las etiquetas y formato previstos.