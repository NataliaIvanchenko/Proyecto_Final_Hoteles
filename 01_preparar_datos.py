from pathlib import Path
import pandas as pd

# 1. Leer el original. En este conjunto, "NULL" no es un dato ausente:
# los autores indican que significa "no aplica" (por ejemplo, reserva sin agencia).
# Por eso solo se leen como ausentes las celdas "NA" o vacías.
carpeta = Path(__file__).resolve().parent.parent
datos = pd.read_csv(carpeta / 'datos/originales/hotels.csv',
                    keep_default_na=False, na_values=['NA', ''])
filas_originales = len(datos)

# 2. Crear la fecha de llegada y el mes de llegada.
meses_ingles = {'January': 1, 'February': 2, 'March': 3, 'April': 4, 'May': 5,
                'June': 6, 'July': 7, 'August': 8, 'September': 9,
                'October': 10, 'November': 11, 'December': 12}
datos['numero_mes'] = datos['arrival_date_month'].map(meses_ingles)
datos['fecha_llegada'] = pd.to_datetime(dict(
    year=datos['arrival_date_year'], month=datos['numero_mes'],
    day=datos['arrival_date_day_of_month']))
datos['mes'] = datos['fecha_llegada'].dt.to_period('M').dt.to_timestamp()
datos['reservation_status_date'] = pd.to_datetime(datos['reservation_status_date'])

# 3. Traducir las categorías principales sin perder el código original.
hoteles = {'City Hotel': 'Hotel de ciudad', 'Resort Hotel': 'Hotel resort'}
segmentos = {'Online TA': 'Agencia online', 'Offline TA/TO': 'Agencia o turoperador offline',
             'Groups': 'Grupos', 'Direct': 'Directo', 'Corporate': 'Empresas',
             'Complementary': 'Cortesía', 'Aviation': 'Aviación',
             'Undefined': 'Sin información'}
depositos = {'No Deposit': 'Sin depósito', 'Non Refund': 'No reembolsable',
             'Refundable': 'Reembolsable'}
estados = {'Check-Out': 'Estancia realizada', 'Canceled': 'Cancelada',
           'No-Show': 'No presentado'}
# Según la documentación, "Undefined" y "SC" significan lo mismo: sin régimen de comidas.
regimen = {'BB': 'Alojamiento y desayuno', 'HB': 'Media pensión',
           'FB': 'Pensión completa', 'SC': 'Sin comidas', 'Undefined': 'Sin comidas'}
tipos_cliente = {'Transient': 'Individual', 'Transient-Party': 'Individual asociado',
                 'Contract': 'Contrato', 'Group': 'Grupo'}

datos['hotel_es'] = datos['hotel'].map(hoteles)
datos['segmento'] = datos['market_segment'].map(segmentos)
datos['deposito'] = datos['deposit_type'].map(depositos)
datos['estado'] = datos['reservation_status'].map(estados)
datos['regimen'] = datos['meal'].map(regimen)
datos['tipo_cliente'] = datos['customer_type'].map(tipos_cliente)
assert datos[['hotel_es', 'segmento', 'deposito', 'estado', 'regimen',
              'tipo_cliente']].notna().all().all(), 'Hay categorías sin traducir'

# 4. Textos: país desconocido como «Sin información»; agencia y empresa NULL como «No aplica».
datos['pais'] = datos['country'].replace('NULL', 'Sin información')
datos['agencia'] = datos['agent'].replace('NULL', 'No aplica')
datos['empresa'] = datos['company'].replace('NULL', 'No aplica')

# 5. Variables calculadas.
datos['noches'] = datos['stays_in_weekend_nights'] + datos['stays_in_week_nights']
# Los 4 valores ausentes de niños se mantienen ausentes: no se suponen ceros.
datos['huespedes'] = datos['adults'] + datos['children'] + datos['babies']
datos['cancelada'] = datos['is_canceled'] == 1
datos['estancia_realizada'] = datos['reservation_status'] == 'Check-Out'
datos['habitacion_distinta'] = datos['reserved_room_type'] != datos['assigned_room_type']
# Ingreso estimado de alojamiento: ADR por noches, solo en estancias realizadas
# y sin los dos precios incoherentes (negativo o superior a 1.000).
precio_coherente = datos['adr'].between(0, 1000)
datos['ingreso_estimado'] = (datos['adr'] * datos['noches']).where(
    datos['estancia_realizada'] & precio_coherente)
datos['noches_vendidas'] = datos['noches'].where(datos['estancia_realizada'], 0)

# 6. Marcas de revisión. No se borra ninguna fila del original.
adultos_ninos_bebes = datos['adults'] + datos['children'].fillna(0) + datos['babies']
datos['sin_huespedes'] = adultos_ninos_bebes == 0
datos['sin_noches'] = datos['noches'] == 0
datos['adr_negativo'] = datos['adr'] < 0
# Un único ADR de 5.400 frente a un percentil 99,9 de unos 326: se considera error de registro.
datos['adr_extremo'] = datos['adr'] > 1000
datos['adr_cero'] = datos['adr'] == 0
# Filas exactamente iguales en las 32 columnas originales. Sin identificador de reserva
# no se puede saber si son duplicados o reservas distintas (por ejemplo, de un grupo).
columnas_originales = list(pd.read_csv(carpeta / 'datos/originales/hotels.csv', nrows=0).columns)
datos['fila_repetida'] = datos.duplicated(subset=columnas_originales, keep='first')

# Las reservas sin ningún huésped son incoherentes y quedan fuera del análisis.
datos['incluida_analisis'] = ~datos['sin_huespedes']
# El precio se analiza en estancias realizadas, con noches y un ADR válido mayor que cero.
datos['valida_precio'] = (datos['incluida_analisis'] & datos['estancia_realizada']
                          & ~datos['sin_noches'] & (datos['adr'] > 0)
                          & ~datos['adr_extremo'])

# 7. Renombrar al español y ordenar las columnas.
datos = datos.rename(columns={
    'arrival_date_year': 'ano', 'lead_time': 'antelacion_dias',
    'arrival_date_week_number': 'semana', 'arrival_date_day_of_month': 'dia',
    'stays_in_weekend_nights': 'noches_fin_semana', 'stays_in_week_nights': 'noches_entre_semana',
    'adults': 'adultos', 'children': 'ninos', 'babies': 'bebes',
    'is_repeated_guest': 'cliente_repetidor', 'previous_cancellations': 'cancelaciones_previas',
    'previous_bookings_not_canceled': 'reservas_previas_no_canceladas',
    'reserved_room_type': 'habitacion_reservada', 'assigned_room_type': 'habitacion_asignada',
    'booking_changes': 'cambios_reserva', 'days_in_waiting_list': 'dias_lista_espera',
    'adr': 'precio_medio_noche', 'required_car_parking_spaces': 'plazas_parking',
    'total_of_special_requests': 'peticiones_especiales',
    'reservation_status_date': 'fecha_estado', 'distribution_channel': 'canal_distribucion'
})
datos = datos.drop(columns=['hotel', 'is_canceled', 'arrival_date_month', 'meal', 'country',
                            'market_segment', 'deposit_type', 'customer_type',
                            'reservation_status', 'agent', 'company'])
datos = datos.rename(columns={'hotel_es': 'hotel'})
datos.insert(0, 'id_fila', range(1, len(datos) + 1))
primeras = ['id_fila', 'hotel', 'fecha_llegada', 'mes', 'ano', 'numero_mes']
datos = datos[primeras + [c for c in datos.columns if c not in primeras]]

# 8. Comprobaciones.
assert len(datos) == filas_originales, 'Se han perdido filas'
assert len(datos) >= 50000, 'No se alcanza el mínimo de filas'
assert len(datos.columns) >= 20, 'No se alcanza el mínimo de columnas'
assert datos['mes'].nunique() == 26, 'El periodo debe tener 26 meses'
assert (datos['antelacion_dias'] >= 0).all()
assert datos['cancelada'].eq(datos['estado'] != 'Estancia realizada').all()

# 9. Guardar la tabla limpia y las listas de revisión.
salida = carpeta / 'datos/limpios'
salida.mkdir(parents=True, exist_ok=True)
datos.to_csv(salida / 'reservas_hoteles_2015_2017.csv', index=False, encoding='utf-8-sig')

columnas_revision = ['id_fila', 'hotel', 'fecha_llegada', 'estado', 'adultos', 'ninos',
                     'bebes', 'noches', 'precio_medio_noche', 'segmento']
revisiones = []
for marca, motivo, tratamiento in [
    ('sin_huespedes', 'Cero adultos, niños y bebés', 'Excluida de todo el análisis'),
    ('adr_negativo', 'Precio medio por noche negativo', 'Excluida del análisis de precio'),
    ('adr_extremo', 'Precio medio por noche superior a 1.000', 'Excluida del análisis de precio'),
]:
    parte = datos.loc[datos[marca], columnas_revision].copy()
    parte['motivo'] = motivo
    parte['tratamiento'] = tratamiento
    revisiones.append(parte)
pd.concat(revisiones).to_csv(salida / 'revision_registros.csv', index=False, encoding='utf-8-sig')

print('Filas:', len(datos))
print('Columnas:', len(datos.columns))
print('Meses:', datos['mes'].nunique(), '| desde', datos['mes'].min().date(), 'hasta', datos['mes'].max().date())
print('Datos ausentes por columna:')
ausentes = datos.isna().sum()
print(ausentes[ausentes > 0].to_string())
for marca in ['sin_huespedes', 'sin_noches', 'adr_negativo', 'adr_extremo', 'adr_cero', 'fila_repetida']:
    print(f'{marca}:', int(datos[marca].sum()))
print('Filas incluidas en el análisis:', int(datos['incluida_analisis'].sum()))
print('Estancias válidas para precio:', int(datos['valida_precio'].sum()))
