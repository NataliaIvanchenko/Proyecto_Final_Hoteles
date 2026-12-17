from pathlib import Path
import pandas as pd

# 1. Leer las reservas incluidas en el análisis.
carpeta = Path(__file__).resolve().parent.parent
datos = pd.read_csv(carpeta / 'datos/limpios/reservas_hoteles_2015_2017.csv')
datos = datos[datos['incluida_analisis']].copy()
datos['cancelada_num'] = datos['cancelada'].astype(int)
salida = carpeta / 'resultados'

# 2. Correlación de Spearman de cada variable con la cancelación (0 = no, 1 = sí).
# Compara el orden de los valores y va de -1 a 1. Es adecuada porque la antelación
# y otras variables tienen valores extremos y distribuciones muy asimétricas.
# El precio se toma de todas las reservas con un precio coherente (de 0 a 1.000),
# porque las canceladas también tienen precio registrado.
variables = {
    'antelacion_dias': 'Antelación de la reserva (días)',
    'peticiones_especiales': 'Peticiones especiales',
    'cambios_reserva': 'Cambios en la reserva',
    'plazas_parking': 'Plazas de parking solicitadas',
    'cancelaciones_previas': 'Cancelaciones previas del cliente',
    'precio_medio_noche': 'Precio medio por noche',
    'noches': 'Noches reservadas',
    'cliente_repetidor': 'Cliente repetidor',
}
precio_coherente = datos['precio_medio_noche'].between(0, 1000)
resultados = []
for columna, nombre in variables.items():
    base = datos[precio_coherente] if columna == 'precio_medio_noche' else datos
    pares = base[[columna, 'cancelada_num']].dropna()
    rangos = pares.rank()  # Spearman = correlación de los rangos (empates promediados)
    correlacion = rangos[columna].corr(rangos['cancelada_num'])
    resultados.append({'variable': nombre, 'columna': columna, 'numero_reservas': len(pares),
                       'correlacion_spearman': correlacion})
correlaciones = pd.DataFrame(resultados).sort_values('correlacion_spearman')

# 3. Prueba de sensibilidad: las mismas correlaciones sin las filas idénticas.
sin_repetidas = datos[~datos['fila_repetida']]
sensibles = []
for columna in variables:
    base = sin_repetidas
    if columna == 'precio_medio_noche':
        base = base[base['precio_medio_noche'].between(0, 1000)]
    rangos = base[[columna, 'cancelada_num']].dropna().rank()
    sensibles.append(rangos[columna].corr(rangos['cancelada_num']))
correlaciones['correlacion_sin_filas_identicas'] = pd.Series(
    sensibles, index=range(len(variables))).reindex(correlaciones.index)

# 4. Tasa de cancelación por tramos de antelación, para ver la relación en porcentajes.
tramos = [-1, 7, 30, 90, 180, 365, datos['antelacion_dias'].max()]
etiquetas = ['0-7 días', '8-30 días', '31-90 días', '91-180 días', '181-365 días', 'Más de 365 días']
datos['tramo_antelacion'] = pd.cut(datos['antelacion_dias'], bins=tramos, labels=etiquetas)
por_antelacion = datos.groupby(['tramo_antelacion', 'hotel'], observed=True).agg(
    reservas=('id_fila', 'size'), tasa_cancelacion_pct=('cancelada', 'mean')).reset_index()
por_antelacion['tasa_cancelacion_pct'] *= 100
total_tramos = datos.groupby('tramo_antelacion', observed=True).agg(
    reservas=('id_fila', 'size'), tasa_cancelacion_pct=('cancelada', 'mean')).reset_index()
total_tramos['tasa_cancelacion_pct'] *= 100
total_tramos['hotel'] = 'Ambos hoteles'
por_antelacion = pd.concat([por_antelacion, total_tramos], ignore_index=True)

# 5. Cancelación según peticiones especiales.
por_peticiones = datos.groupby('peticiones_especiales').agg(
    reservas=('id_fila', 'size'), tasa_cancelacion_pct=('cancelada', 'mean')).reset_index()
por_peticiones['tasa_cancelacion_pct'] *= 100

assert correlaciones['correlacion_spearman'].between(-1, 1).all()
assert total_tramos['reservas'].sum() == len(datos)
correlaciones.to_csv(salida / 'correlaciones_cancelacion.csv', index=False, encoding='utf-8-sig')
por_antelacion.to_csv(salida / 'cancelacion_por_antelacion.csv', index=False, encoding='utf-8-sig')
por_peticiones.to_csv(salida / 'cancelacion_por_peticiones.csv', index=False, encoding='utf-8-sig')

print(correlaciones.to_string(index=False, float_format='%.4f'))
print()
print(por_antelacion.to_string(index=False, float_format='%.2f'))
print()
print(por_peticiones.to_string(index=False, float_format='%.2f'))
