# Especificación: calculadora de rentabilidad neta de pisos de alquiler

## Objetivo

Crear un programa interactivo de consola, en español, para uso personal. El programa pregunta los datos de un piso de alquiler, calcula los ingresos y gastos anuales, y muestra la rentabilidad neta de caja sobre la inversión total inicial. No incluye código en esta especificación.

## Entradas

Todos los importes se introducen en euros. Los gastos recurrentes se introducen como totales anuales por categoría; los gastos hipotecarios se introducen mediante cuota y número de cuotas.

### Formato de los números

Los importes se escriben en formato español: la coma separa los decimales y el punto, opcional, separa los miles.

| Se escribe | Resultado |
|---|---|
| `1200` | 1.200 € |
| `1.200` | 1.200 € |
| `1200,50` | 1.200,50 € |
| `1.200,50` | 1.200,50 € |
| `160.000` | 160.000 € |
| `0,5` | 0,50 € |
| `1200.50` | inválido: el punto no separa decimales |
| `12.00` | inválido: tras un punto de miles van tres cifras |
| `1,200.50` | inválido: formato inglés |
| `1200,505` | inválido: más de dos decimales |
| `NaN`, `Infinity`, `1e3` | inválido: no es un importe escrito con cifras |

Ante un formato inválido se muestra un ejemplo correcto (`1.200,50`) y se vuelve a pedir el dato.

### Inversión inicial

El programa pide cada concepto por separado y suma los importes para obtener la inversión total:

- Precio del piso.
- Impuestos y otros gastos de compra.
- Reformas.
- Muebles y equipamiento.
- Gastos de broker.
- Gastos de inmobiliaria.

### Alquiler

- Alquiler mensual previsto.
- Meses vacíos al año, de 0 a 12. Los ingresos se calculan solo para los meses ocupados.

### Gastos recurrentes anuales

- Seguro de hogar.
- Seguro de alquiler.
- IBI.
- Comunidad.
- Mantenimiento.
- Gestión.
- Otros gastos (opcional; si no hay, se introduce 0).

### Hipoteca

- Cuota mensual completa, incluyendo capital e intereses. Si no hay hipoteca, se introduce 0.
- Número de cuotas pagadas al año, de 0 a 12.

## Salidas

Mostrar importes y porcentajes redondeados a dos decimales, sin redondear valores intermedios:

El redondeo es el del colegio: si cae justo en la mitad, se aleja del cero (2,345 → 2,35 y −2,345 → −2,35). Los importes se muestran en formato español (`1.200,50 €`).

**Supuesto:** si un valor negativo se queda en cero al redondear (por ejemplo −0,001), se muestra `0,00`, sin el signo menos.

- Inversión total inicial.
- Ingresos brutos posibles del año (alquiler mensual × 12).
- Ingresos estimados tras descontar los meses vacíos.
- Total de gastos recurrentes anuales, con desglose por categoría.
- Gasto hipotecario anual.
- Gastos anuales totales, incluidos gastos recurrentes e hipoteca.
- Resultado neto anual antes de impuestos.
- Flujo neto mensual medio (resultado neto anual ÷ 12; puede ser negativo).
- Rentabilidad neta anual de caja sobre la inversión total (resultado neto anual ÷ inversión total × 100; puede ser negativa).

## Reglas

1. La inversión total inicial es la suma de todos los conceptos de inversión inicial indicados.
2. Ingresos brutos posibles = alquiler mensual × 12.
3. Ingresos estimados = alquiler mensual × (12 − meses vacíos).
4. Gastos recurrentes anuales = suma de seguros, IBI, comunidad, mantenimiento, gestión y otros gastos.
5. Gasto hipotecario anual = cuota mensual × número de cuotas pagadas al año. Se descuenta la cuota completa, no solo intereses.
6. Gastos anuales totales = gastos recurrentes anuales + gasto hipotecario anual.
7. Resultado neto anual antes de impuestos = ingresos estimados − gastos anuales totales.
8. Flujo neto mensual medio = resultado neto anual ÷ 12, incluidos los meses vacíos.
9. Rentabilidad neta anual de caja (%) = resultado neto anual ÷ inversión total inicial × 100.
10. Si un dato no aplica, se introduce 0. No se estiman impuestos ni deducciones automáticamente.
11. Los importes negativos no son válidos. El precio y la inversión total deben ser mayores que 0. Si la inversión total calculada es 0, no se puede calcular el porcentaje y el programa debe mostrar un error claro.
12. Los meses vacíos y el número de cuotas deben ser números enteros entre 0 y 12, inclusive. Ante una entrada inválida, se debe explicar el error y pedir de nuevo ese dato.

## Casos de prueba con números

### 1. Rentabilidad positiva sin hipoteca

Entradas: precio 160.000 €, impuestos y gastos de compra 16.000 €, reformas 4.000 €, muebles 0 €, broker 0 €, inmobiliaria 0 €. Alquiler 1.200 €/mes, 0 meses vacíos. Gastos anuales: hogar 200 €, alquiler 250 €, IBI 600 €, comunidad 900 €, mantenimiento 500 €, gestión 400 €, otros 150 €. Hipoteca: cuota 0 €, cuotas 0.

Esperado: inversión total 180.000 €; ingresos posibles y estimados 14.400 €; gastos recurrentes y totales 3.000 €; resultado neto anual 11.400 €; flujo neto mensual medio 950 €; rentabilidad neta anual 6,33 %.

### 2. Mes vacío e hipoteca reducen el flujo

Entradas: precio 150.000 €, impuestos y gastos de compra 15.000 €, reformas 10.000 €, muebles 3.000 €, broker 1.500 €, inmobiliaria 3.000 €. Alquiler 1.000 €/mes, 1 mes vacío. Gastos anuales: hogar 200 €, alquiler 250 €, IBI 600 €, comunidad 900 €, mantenimiento 500 €, gestión 600 €, otros 100 €. Hipoteca: cuota completa 700 €/mes, 12 cuotas.

Esperado: inversión total 182.500 €; ingresos posibles 12.000 €; ingresos estimados 11.000 €; gastos recurrentes 3.150 €; gasto hipotecario 8.400 €; gastos totales 11.550 €; resultado neto anual −550 €; flujo neto mensual medio −45,83 €; rentabilidad neta anual −0,30 %.

### 3. Sin meses ocupados

Entradas: inversión total calculada 100.000 € (por ejemplo, precio 90.000 € y otros conceptos iniciales por 10.000 €); alquiler 900 €/mes; 12 meses vacíos; gastos recurrentes anuales 1.000 €; hipoteca 0 €.

Esperado: ingresos posibles 10.800 €; ingresos estimados 0 €; resultado neto anual −1.000 €; flujo neto mensual medio −83,33 €; rentabilidad neta −1,00 %.

## Casos raros

- Cero meses vacíos: se computan 12 meses de alquiler.
- Doce meses vacíos: los ingresos estimados son 0 €, aunque se muestre el alquiler bruto posible.
- Cuota hipotecaria 0 € y cero cuotas: no hay gasto hipotecario.
- Resultado anual exactamente 0 €: flujo mensual 0 € y rentabilidad 0 %.
- Gastos mayores que ingresos: mostrar resultado, flujo y rentabilidad negativos, sin convertirlos en cero.
- Entrada vacía, texto donde se espera un importe, importe negativo o meses/cuotas fuera del rango: indicar qué dato es inválido y volver a solicitarlo.
- Inversión total 0 €: no dividir por cero; pedir corregir las entradas antes de mostrar la rentabilidad.

## Fuera de alcance

- Impuestos sobre el beneficio del alquiler: el resultado es antes de impuestos.
- Cálculo fiscal de deducciones, amortización o tramos tributarios.
- Revalorización del piso, plusvalía, venta futura o costes de venta.
- Vacantes parciales de un mes, impagos específicos o cambios de alquiler durante el año.
- Desglosar el coste hipotecario entre capital e intereses: se descuenta la cuota completa tal como indicó el usuario.
- Análisis de financiación por separado, retorno sobre capital propio o comparación entre varios pisos.
- Guardar datos, generar informes o usar una interfaz gráfica.

## Supuestos que he hecho sin preguntarte

- La moneda de trabajo es el euro.
- Los importes recurrentes se proporcionan como estimaciones anuales; los meses vacíos descuentan meses completos de alquiler.
- La cuota mensual hipotecaria se mantiene igual durante el año y el usuario introduce el número real de cuotas pagadas.
- La rentabilidad solicitada se interpreta como rentabilidad neta de caja: descuenta la cuota hipotecaria completa y divide el resultado entre el coste total inicial del piso. Por eso puede ser negativa.
- Un dato opcional no aplicable se representa con 0; los demás importes requeridos deben ser números no negativos.
- (Aceptado) Los importes admiten como máximo dos decimales (céntimos).
- (Aceptado) No se escribe el símbolo `€` ni espacios entre cifras; los espacios al principio y al final se ignoran.
- La lista de inversión inicial acordada incluye precio, impuestos y gastos de compra, reformas, muebles/equipamiento, broker e inmobiliaria.
