from pathlib import Path
import pandas as pd
from paises import nombre_pais

# 1. Leer los datos preparados. Cada fila es una reserva.
carpeta = Path(__file__).resolve().parent.parent
datos = pd.read_csv(carpeta / 'datos/limpios/reservas_hoteles_2015_2017.csv')
datos['mes'] = pd.to_datetime(datos['mes'])
datos = datos[datos['incluida_analisis']].copy()
salida = carpeta / 'resultados'
salida.mkdir(exist_ok=True)
nombres = ['cantidad', 'media', 'desviacion_tipica', 'minimo', 'percentil_25',
           'mediana', 'percentil_75', 'maximo']

# 2. Describir las reservas: antelación, noches, huéspedes y peticiones.
columnas = ['antelacion_dias', 'noches', 'huespedes', 'peticiones_especiales', 'cambios_reserva']
resumen_reservas = datos[columnas].describe().T
resumen_reservas.columns = nombres
resumen_reservas.to_csv(salida / 'resumen_reservas.csv', encoding='utf-8-sig')

# 3. Describir el precio medio por noche solo en estancias válidas.
precio = datos[datos['valida_precio']]
resumen_precio = precio.groupby('hotel')['precio_medio_noche'].describe()
resumen_precio.loc['Ambos hoteles'] = precio['precio_medio_noche'].describe()
resumen_precio.columns = nombres
resumen_precio.to_csv(salida / 'resumen_precio.csv', encoding='utf-8-sig')

# 4. Resumen por hotel.
def resumir(grupo):
    realizadas = grupo[grupo['estancia_realizada']]
    noches = realizadas['noches_vendidas'].sum()
    ingreso = realizadas['ingreso_estimado'].sum()
    return pd.Series({
        'reservas': len(grupo),
        'canceladas': int(grupo['cancelada'].sum()),
        'tasa_cancelacion_pct': grupo['cancelada'].mean() * 100,
        'estancias_realizadas': len(realizadas),
        'noches_vendidas': noches,
        'ingreso_estimado': ingreso,
        # Precio medio ponderado: ingreso total entre noches vendidas.
        'precio_medio_ponderado': ingreso / noches if noches else float('nan'),
        'antelacion_mediana_dias': grupo['antelacion_dias'].median(),
        'noches_medianas': grupo['noches'].median(),
    })

por_hotel = datos.groupby('hotel').apply(resumir, include_groups=False)
por_hotel.loc['Ambos hoteles'] = resumir(datos)
por_hotel.to_csv(salida / 'resumen_por_hotel.csv', encoding='utf-8-sig')

# 5. Evolución mensual por hotel y para ambos (26 meses, julio 2015 – agosto 2017).
mensual = datos.groupby(['mes', 'hotel']).apply(resumir, include_groups=False).reset_index()
ambos = datos.groupby('mes').apply(resumir, include_groups=False).reset_index()
ambos['hotel'] = 'Ambos hoteles'
evolucion = pd.concat([mensual, ambos]).sort_values(['hotel', 'mes']).reset_index(drop=True)
evolucion.to_csv(salida / 'evolucion_mensual.csv', index=False, encoding='utf-8-sig')

# 6. Ranking de países de origen por estancias realizadas.
paises = datos.groupby('pais').agg(
    reservas=('id_fila', 'size'),
    estancias_realizadas=('estancia_realizada', 'sum'),
    tasa_cancelacion_pct=('cancelada', 'mean'),
).reset_index()
paises['tasa_cancelacion_pct'] *= 100
paises['nombre_pais'] = paises['pais'].map(nombre_pais)
paises['porcentaje_estancias'] = paises['estancias_realizadas'] / paises['estancias_realizadas'].sum() * 100
paises = paises.sort_values(['estancias_realizadas', 'pais'], ascending=[False, True])
paises.to_csv(salida / 'clasificacion_paises.csv', index=False, encoding='utf-8-sig')

# 7. Comparar los meses del calendario. Solo 2016 tiene los 12 meses completos.
ano_2016 = evolucion[(evolucion['mes'].dt.year == 2016) & (evolucion['hotel'] != 'Ambos hoteles')]

# Comprobaciones.
assert evolucion.groupby('hotel')['mes'].nunique().eq(26).all()
assert por_hotel.loc['Ambos hoteles', 'reservas'] == len(datos)
assert evolucion[evolucion['hotel'] == 'Ambos hoteles']['reservas'].sum() == len(datos)
assert abs(paises['porcentaje_estancias'].sum() - 100) < 1e-9

print('Resumen de reservas:')
print(resumen_reservas.round(2).to_string())
print('\nPrecio medio por noche (estancias válidas):')
print(resumen_precio.round(2).to_string())
print('\nResumen por hotel:')
print(por_hotel.round(2).to_string())
print('\nDiez países con más estancias realizadas:')
print(paises.head(10).round(2).to_string(index=False))
print('\nAño 2016, precio medio ponderado por mes y hotel:')
print(ano_2016.pivot(index='mes', columns='hotel', values='precio_medio_ponderado').round(2).to_string())
print('\nAño 2016, tasa de cancelación por mes y hotel:')
print(ano_2016.pivot(index='mes', columns='hotel', values='tasa_cancelacion_pct').round(2).to_string())
