from pathlib import Path
import pandas as pd

# 1. Leer las reservas incluidas en el análisis.
carpeta = Path(__file__).resolve().parent.parent
datos = pd.read_csv(carpeta / 'datos/limpios/reservas_hoteles_2015_2017.csv')
datos = datos[datos['incluida_analisis']].copy()
salida = carpeta / 'resultados'


def comparar(columna):
    # Cancelación y antelación sobre todas las reservas; precio solo en estancias válidas.
    tabla = datos.groupby(columna).agg(
        reservas=('id_fila', 'size'),
        tasa_cancelacion_pct=('cancelada', 'mean'),
        antelacion_mediana_dias=('antelacion_dias', 'median'),
        noches_medianas=('noches', 'median'),
    )
    tabla['tasa_cancelacion_pct'] *= 100
    precio = datos[datos['valida_precio']].groupby(columna)['precio_medio_noche']
    tabla['estancias_validas_precio'] = precio.size()
    tabla['precio_mediano_noche'] = precio.median()
    tabla['porcentaje_reservas'] = tabla['reservas'] / len(datos) * 100
    return tabla.reset_index().sort_values('reservas', ascending=False)


# 2. Segmentos de mercado (cada reserva pertenece a uno solo; los grupos se pueden sumar).
segmentos = comparar('segmento')
segmentos.to_csv(salida / 'comparacion_segmentos.csv', index=False, encoding='utf-8-sig')

# 3. Segmentos por hotel, para ver si el patrón se repite en los dos.
segmentos_hotel = datos.groupby(['hotel', 'segmento']).agg(
    reservas=('id_fila', 'size'), tasa_cancelacion_pct=('cancelada', 'mean')).reset_index()
segmentos_hotel['tasa_cancelacion_pct'] *= 100
segmentos_hotel.to_csv(salida / 'segmentos_por_hotel.csv', index=False, encoding='utf-8-sig')

# 4. Tipo de depósito y régimen de comidas.
depositos = comparar('deposito')
depositos.to_csv(salida / 'comparacion_depositos.csv', index=False, encoding='utf-8-sig')
regimen = comparar('regimen')
regimen.to_csv(salida / 'comparacion_regimen.csv', index=False, encoding='utf-8-sig')

assert segmentos['reservas'].sum() == len(datos)
assert depositos['reservas'].sum() == len(datos)

print('Segmentos de mercado:')
print(segmentos.round(2).to_string(index=False))
print('\nTipo de depósito:')
print(depositos.round(2).to_string(index=False))
print('\nRégimen de comidas:')
print(regimen.round(2).to_string(index=False))
print('\nCancelación por hotel y segmento (segmentos con 1.000 reservas o más):')
print(segmentos_hotel[segmentos_hotel['reservas'] >= 1000].round(2).to_string(index=False))
