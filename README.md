# Análisis de reservas y cancelaciones en hoteles

Proyecto de análisis exploratorio y dashboard en Excel sobre las reservas de dos hoteles de Portugal, con llegada entre julio de 2015 y agosto de 2017.

## Objetivo

Estudiar cómo evolucionan las reservas y el precio a lo largo del año, de qué países proceden los clientes, qué segmentos de mercado cancelan más y qué características de la reserva se relacionan con la cancelación.

## Datos y fuentes

| Conjunto | Autores | Archivo |
|---|---|---|
| [Hotel booking demand datasets](https://doi.org/10.1016/j.dib.2018.11.126) | Antonio, de Almeida y Nunes (2019), *Data in Brief* | `datos/originales/hotels.csv` |

El conjunto contiene dos hoteles: un **hotel de ciudad en Lisboa** (79.330 reservas) y un **hotel resort en el Algarve** (40.060 reservas). Cada fila es una reserva, realizada o cancelada. Se usa la copia publicada por [TidyTuesday](https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11), que une los dos archivos originales en uno. La licencia es CC BY 4.0. Los enlaces, la fecha de descarga y las definiciones de los autores están en [FUENTES.txt](FUENTES.txt).

El original se incluye comprimido, sin cambiar sus datos, en `datos/originales/hotels.zip`. El script `00_extraer_originales.py` recupera el CSV.

El conjunto final, `datos/limpios/reservas_hoteles_2015_2017.csv`, contiene "119.390 filas y 49 columnas". Ocupa unos 33 MB, más de lo que GitHub admite en una subida web, así que se entrega comprimido en `reservas_hoteles_2015_2017.zip`. El script `01_preparar_datos.py` lo vuelve a generar. El análisis usa "119.210 reservas" (se excluyen 180 sin huéspedes).

## Organización

```text
datos/originales/   Archivo sin transformar (comprimido)
datos/limpios/      Datos preparados y revisiones
scripts/            Preparación, análisis, gráficos y dashboard en Python
resultados/         Tablas del análisis e informe final
graficos/           Seis gráficos en PNG
dashboard/          Dashboard de Excel
requirements.txt    Bibliotecas de Python
```

## Pasos realizados

1. Lectura del original, sin tratar «NULL» como dato ausente (los autores indican que significa «no aplica»).
2. Creación de la fecha y el mes de llegada, traducción de categorías y cálculo de noches, huéspedes, estancias realizadas e ingreso estimado.
3. Comprobación de valores ausentes, reservas incoherentes, precios extremos y filas repetidas.
4. Análisis descriptivo por hotel y por mes, y ranking de países de origen.
5. Comparación de segmentos de mercado, tipos de depósito y régimen de comidas.
6. Correlaciones de Spearman con la cancelación y cancelación por tramos de antelación.
7. Creación de gráficos y del dashboard con filtros de año, mes y hotel.

Las decisiones de limpieza se aplican sin modificar el original:

| Revisión | Decisión y motivo |
|---|---|
| «NULL» en agencia y empresa | Indicar «No aplica». Según los autores, no es un dato ausente. |
| País «NULL» (488) | Indicar «Sin información», sin atribuir un país inventado. |
| Niños ausentes (4) | Mantenerlos vacíos; una ausencia no es un cero. |
| Reservas sin huéspedes (180) | Cero adultos, niños y bebés: son incoherentes y se excluyen del análisis. |
| Precios incoherentes (2) | Un precio negativo y uno de 5.400 se excluyen del análisis de precio y del ingreso. |
| Precio 0 (1.959) | Se conservan, pero no entran en las medias de precio. |
| Filas idénticas (31.994) | Se conservan: sin identificador de reserva no se puede confirmar que sean duplicados. Se repiten los cálculos principales sin ellas. |
| «Undefined» en comidas | Equivale a «SC» (sin comidas), según la documentación. |

Las revisiones están en [revision_registros.csv](datos/limpios/revision_registros.csv), [calidad_datos.csv](resultados/calidad_datos.csv) y [sensibilidad_filas_repetidas.csv](resultados/sensibilidad_filas_repetidas.csv).

## Cómo ejecutar el análisis

Abrir la carpeta en Visual Studio Code y ejecutar en la terminal:

```bash
python -m pip install -r requirements.txt
python scripts/00_extraer_originales.py
python scripts/01_preparar_datos.py
python scripts/02_revisar_datos.py
python scripts/03_analisis_descriptivo.py
python scripts/04_comparar_segmentos.py
python scripts/05_analisis_estadistico.py
python scripts/06_crear_graficos.py
python scripts/07_crear_dashboard.py
```

Los scripts guardan de nuevo los resultados y conservan el original. El dashboard se entrega ya preparado; si se recalculan los CSV, hay que ejecutar otra vez el script 07 para actualizarlo.

## Dashboard

Abrir [Dashboard_hoteles.xlsx](dashboard/Dashboard_hoteles.xlsx) y cambiar las celdas amarillas de año, mes y hotel (hotel de ciudad, hotel resort o ambos). Cambian los seis indicadores (reservas, tasa de cancelación, estancias realizadas, noches vendidas, precio medio por noche e ingreso estimado), el top 10 de países del mes y el gráfico del año.

La hoja «Datos mensuales» contiene los resúmenes que alimentan las fórmulas, y la hoja «Notas» las definiciones. El libro funciona sin ejecutar Python. Solo hay datos de julio de 2015 a agosto de 2017; los meses fuera de ese periodo aparecen como «Sin datos».

## Informe del análisis

Se cancela el **37,08 %** de las reservas: el 41,79 % en el hotel de ciudad y el 27,77 % en el resort. El precio medio por noche de las estancias realizadas es 106,98 en el hotel de ciudad y 96,82 en el resort; la fuente no indica la moneda.

El resort es muy estacional: en 2016 su precio por noche pasó de 45,88 en enero a 176,57 en agosto. El hotel de ciudad varía menos.

Portugal aporta el 27,97 % de las estancias, seguido de Reino Unido, Francia, España y Alemania. Las reservas de clientes de Portugal se cancelan en el 56,73 % de los casos.

Por segmento, los **grupos** cancelan el 61,11 % y las **reservas directas** solo el 15,37 %. La **antelación** es la variable más relacionada con la cancelación ("correlación de Spearman 0,32"): se cancela el 9,60 % de las reservas hechas con una semana o menos y el 67,65 % de las hechas con más de un año. Las reservas con peticiones especiales cancelan menos (correlación de -0,26).

**Atención a las filas idénticas:** si se eliminan las 31.994 filas idénticas, la cancelación total baja al 27,52 %. El orden de los resultados se mantiene, pero las tasas deben leerse como valores máximos.

El [informe final](resultados/informe_final.txt) amplía los resultados y explica el método. Los seis gráficos muestran las [reservas mensuales](graficos/01_reservas_mensuales.png), el [precio mensual](graficos/02_precio_medio_mensual.png), los [países de origen](graficos/03_paises_origen.png), la [cancelación por segmento](graficos/04_cancelacion_segmentos.png), la [cancelación por antelación](graficos/05_cancelacion_antelacion.png) y las [correlaciones](graficos/06_correlaciones_cancelacion.png).

## Limitaciones

- Son dos hoteles de Portugal entre 2015 y 2017; no representan al sector hotelero.
- Las filas idénticas no se pueden confirmar como duplicados y cambian bastante las tasas.
- La fuente no indica la moneda. El ingreso es una estimación (precio medio por noches), no la facturación real.
- El 99,36 % de las reservas no reembolsables figura como cancelado, un resultado contrario a lo esperable y concentrado en filas idénticas. No se ha podido explicar.
- El código de país «CN» aparece junto a «CHN» (China) y no se ha unido.
- Se estudian asociaciones, sin pruebas de significación. No se pueden deducir causas.
