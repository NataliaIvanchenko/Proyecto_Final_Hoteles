from pathlib import Path
import pandas as pd

# Revisar la calidad de los datos preparados y guardar un resumen de las decisiones.
carpeta = Path(__file__).resolve().parent.parent
datos = pd.read_csv(carpeta / 'datos/limpios/reservas_hoteles_2015_2017.csv')

revisiones = [
    ('Filas del original', len(datos), 'Se conservan todas en la tabla limpia'),
    ('Valores ausentes en niños', int(datos['ninos'].isna().sum()),
     'Se mantienen vacíos; no se suponen ceros'),
    ('País «NULL»', int((datos['pais'] == 'Sin información').sum()),
     'Se indica «Sin información»'),
    ('Reservas sin agencia («NULL»)', int((datos['agencia'] == 'No aplica').sum()),
     'Según los autores, NULL significa «no aplica», no dato ausente'),
    ('Reservas sin empresa («NULL»)', int((datos['empresa'] == 'No aplica').sum()),
     'Según los autores, NULL significa «no aplica», no dato ausente'),
    ('Reservas sin huéspedes', int(datos['sin_huespedes'].sum()),
     'Incoherentes: excluidas de todo el análisis'),
    ('Reservas de cero noches', int(datos['sin_noches'].sum()),
     'Se conservan; quedan fuera del análisis de precio'),
    ('Precio medio por noche negativo', int(datos['adr_negativo'].sum()),
     'Excluido del análisis de precio'),
    ('Precio medio por noche superior a 1.000', int(datos['adr_extremo'].sum()),
     'Probable error de registro: excluido del análisis de precio'),
    ('Precio medio por noche igual a 0', int(datos['adr_cero'].sum()),
     'Se conserva; queda fuera de las medias de precio'),
    ('Filas idénticas a otra anterior', int(datos['fila_repetida'].sum()),
     'Se conservan: sin identificador no se puede confirmar que sean duplicados'),
]
calidad = pd.DataFrame(revisiones, columns=['revision', 'filas', 'decision'])

# Prueba de sensibilidad: ¿cambian los resultados si las filas idénticas fueran duplicados?
analisis = datos[datos['incluida_analisis']]
sin_repetidas = analisis[~analisis['fila_repetida']]
sensibilidad = pd.DataFrame({
    'version': ['Todas las filas', 'Sin filas idénticas'],
    'reservas': [len(analisis), len(sin_repetidas)],
    'tasa_cancelacion_pct': [analisis['cancelada'].mean() * 100,
                             sin_repetidas['cancelada'].mean() * 100],
    'tasa_cancelacion_ciudad_pct': [
        analisis.loc[analisis['hotel'] == 'Hotel de ciudad', 'cancelada'].mean() * 100,
        sin_repetidas.loc[sin_repetidas['hotel'] == 'Hotel de ciudad', 'cancelada'].mean() * 100],
    'tasa_cancelacion_resort_pct': [
        analisis.loc[analisis['hotel'] == 'Hotel resort', 'cancelada'].mean() * 100,
        sin_repetidas.loc[sin_repetidas['hotel'] == 'Hotel resort', 'cancelada'].mean() * 100],
})
# ¿Qué tipo de reservas se repiten más?
repetidas_por_deposito = analisis.groupby('deposito').agg(
    reservas=('id_fila', 'size'),
    filas_repetidas=('fila_repetida', 'sum')).reset_index()
repetidas_por_deposito['porcentaje_repetidas'] = (
    repetidas_por_deposito['filas_repetidas'] / repetidas_por_deposito['reservas'] * 100)

salida = carpeta / 'resultados'
salida.mkdir(exist_ok=True)
calidad.to_csv(salida / 'calidad_datos.csv', index=False, encoding='utf-8-sig')
sensibilidad.to_csv(salida / 'sensibilidad_filas_repetidas.csv', index=False, encoding='utf-8-sig')
repetidas_por_deposito.to_csv(salida / 'filas_repetidas_por_deposito.csv', index=False,
                              encoding='utf-8-sig')

print(calidad.to_string(index=False))
print()
print(sensibilidad.to_string(index=False, float_format='%.2f'))
print()
print(repetidas_por_deposito.to_string(index=False, float_format='%.2f'))
