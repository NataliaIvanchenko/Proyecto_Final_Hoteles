from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# 1. Leer los resúmenes calculados en los pasos anteriores.
carpeta = Path(__file__).resolve().parent.parent
resultados = carpeta / 'resultados'
salida = carpeta / 'graficos'
salida.mkdir(exist_ok=True)
evolucion = pd.read_csv(resultados / 'evolucion_mensual.csv', parse_dates=['mes'])
paises = pd.read_csv(resultados / 'clasificacion_paises.csv')
segmentos = pd.read_csv(resultados / 'comparacion_segmentos.csv')
antelacion = pd.read_csv(resultados / 'cancelacion_por_antelacion.csv')
correlaciones = pd.read_csv(resultados / 'correlaciones_cancelacion.csv')

# Colores: un color fijo por hotel en todos los gráficos.
AZUL, NARANJA, ROJO = '#257de0', '#f47230', '#ec4647'
TEXTO, TEXTO_SEC, REJILLA = '#191919', '#666666', '#e5e5e5'
COLOR_HOTEL = {'Hotel de ciudad': AZUL, 'Hotel resort': NARANJA}
FUENTE = 'Fuente: Antonio, de Almeida y Nunes (2019), Hotel booking demand datasets, Data in Brief.'

plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': TEXTO_SEC,
                     'xtick.color': TEXTO_SEC, 'ytick.color': TEXTO_SEC,
                     'axes.titlesize': 14, 'axes.titleweight': 'bold',
                     'axes.titlecolor': TEXTO, 'axes.titlelocation': 'left'})


def miles(valor, posicion=None):
    return f'{valor:,.0f}'.replace(',', '.')


def coma(valor, decimales=1):
    return f'{valor:.{decimales}f}'.replace('.', ',')


def guardar(nombre, nota):
    plt.figtext(0.01, 0.015, nota + '\n' + FUENTE, fontsize=8.5, color=TEXTO_SEC)
    plt.tight_layout(rect=[0, 0.08, 1, 1])
    plt.savefig(salida / nombre, dpi=160)
    plt.close()


# 2. Reservas por mes de llegada: estancias realizadas y canceladas (ambos hoteles).
ambos = evolucion[evolucion['hotel'] == 'Ambos hoteles']
etiquetas = ambos['mes'].dt.strftime('%m/%Y')
realizadas = ambos['reservas'] - ambos['canceladas']
fig, ax = plt.subplots(figsize=(12, 6))
ax.bar(etiquetas, realizadas, color=AZUL, width=0.75, label='Realizadas',
       edgecolor='white', linewidth=1)
ax.bar(etiquetas, ambos['canceladas'], bottom=realizadas, color=NARANJA, width=0.75,
       label='Canceladas o no presentadas', edgecolor='white', linewidth=1)
ax.set_title('Reservas por mes de llegada en los dos hoteles')
ax.set_ylabel('Reservas')
ax.yaxis.set_major_formatter(FuncFormatter(miles))
ax.grid(axis='y', color=REJILLA)
ax.set_axisbelow(True)
ax.tick_params(axis='x', rotation=60)
ax.legend(frameon=False, loc='upper left', ncol=2)
guardar('01_reservas_mensuales.png',
        'Julio de 2015–agosto de 2017. Las no presentadas se cuentan como canceladas, igual que en el original.')

# 3. Precio medio por noche cada mes, por hotel.
fig, ax = plt.subplots(figsize=(12, 6))
for hotel, color in COLOR_HOTEL.items():
    serie = evolucion[evolucion['hotel'] == hotel]
    ax.plot(serie['mes'], serie['precio_medio_ponderado'], color=color, linewidth=2,
            marker='o', markersize=4)
    ultimo = serie.iloc[-1]
    ax.annotate(hotel, (ultimo['mes'], ultimo['precio_medio_ponderado']),
                xytext=(8, 0), textcoords='offset points', va='center', color=TEXTO)
ax.set_title('Precio medio por noche de las estancias realizadas')
ax.set_ylabel('Ingreso estimado / noches vendidas')
ax.set_ylim(bottom=0)
ax.set_xlim(right=evolucion['mes'].max() + pd.Timedelta(days=110))
marcas = pd.date_range('2015-07-01', '2017-08-01', freq='3MS')
ax.set_xticks(marcas, marcas.strftime('%m/%Y'))
ax.grid(axis='y', color=REJILLA)
ax.set_axisbelow(True)
guardar('02_precio_medio_mensual.png',
        'Precio medio ponderado (ADR). La fuente no indica la moneda; los hoteles están en Portugal.')

# 4. Diez países de origen con más estancias realizadas.
top = paises.head(10).iloc[::-1]
fig, ax = plt.subplots(figsize=(11, 6.5))
barras = ax.barh(top['nombre_pais'], top['estancias_realizadas'], color=AZUL, height=0.7)
ax.bar_label(barras, labels=[f'{miles(n)} ({coma(p)} %)' for n, p in
                             zip(top['estancias_realizadas'], top['porcentaje_estancias'])],
             padding=4, color=TEXTO, fontsize=10)
ax.set_title('Diez países de origen con más estancias realizadas')
ax.set_xlabel('Estancias realizadas (porcentaje sobre el total)')
ax.xaxis.set_major_formatter(FuncFormatter(miles))
ax.set_xlim(right=top['estancias_realizadas'].max() * 1.2)
ax.grid(axis='x', color=REJILLA)
ax.set_axisbelow(True)
guardar('03_paises_origen.png', 'Ambos hoteles, julio de 2015–agosto de 2017.')

# 5. Tasa de cancelación por segmento de mercado.
seg = segmentos[segmentos['segmento'] != 'Sin información'].sort_values('tasa_cancelacion_pct')
etiquetas = seg['segmento'] + '\n(' + seg['reservas'].map(miles) + ' reservas)'
fig, ax = plt.subplots(figsize=(11, 7))
barras = ax.barh(etiquetas, seg['tasa_cancelacion_pct'], color=AZUL, height=0.7)
ax.bar_label(barras, labels=[f'{coma(v)} %' for v in seg['tasa_cancelacion_pct']],
             padding=4, color=TEXTO, fontsize=10,
             bbox=dict(facecolor='white', edgecolor='none', pad=1))
media = segmentos['tasa_cancelacion_pct'].mul(segmentos['reservas']).sum() / segmentos['reservas'].sum()
ax.axvline(media, color=TEXTO_SEC, linestyle='--', linewidth=1, zorder=0)
ax.set_ylim(-0.6, len(seg) - 0.1)
ax.text(media, len(seg) - 0.4, f' Media global: {coma(media)} %', color=TEXTO_SEC,
        fontsize=9.5, va='center')
ax.set_title('Tasa de cancelación por segmento de mercado')
ax.set_xlabel('Reservas canceladas o no presentadas (%)')
ax.set_xlim(0, 75)
ax.grid(axis='x', color=REJILLA)
ax.set_axisbelow(True)
guardar('04_cancelacion_segmentos.png',
        'Ambos hoteles. Se omiten 2 reservas sin segmento. Cada reserva pertenece a un único segmento.')

# 6. Tasa de cancelación según la antelación de la reserva, por hotel.
orden = ['0-7 días', '8-30 días', '31-90 días', '91-180 días', '181-365 días', 'Más de 365 días']
fig, ax = plt.subplots(figsize=(12, 6))
ancho = 0.38
for i, (hotel, color) in enumerate(COLOR_HOTEL.items()):
    serie = antelacion[antelacion['hotel'] == hotel].set_index('tramo_antelacion').loc[orden]
    posiciones = [x + (i - 0.5) * (ancho + 0.02) for x in range(len(orden))]
    barras = ax.bar(posiciones, serie['tasa_cancelacion_pct'], width=ancho, color=color,
                    label=hotel)
    ax.bar_label(barras, labels=[f'{v:.0f} %' for v in serie['tasa_cancelacion_pct']],
                 padding=3, color=TEXTO, fontsize=9)
ax.set_xticks(range(len(orden)), orden)
ax.set_title('Cuanto antes se reserva, más se cancela')
ax.set_ylabel('Reservas canceladas o no presentadas (%)')
ax.set_xlabel('Días entre la reserva y la llegada')
ax.set_ylim(0, 85)
ax.grid(axis='y', color=REJILLA)
ax.set_axisbelow(True)
ax.legend(frameon=False, loc='upper left')
guardar('05_cancelacion_antelacion.png', 'Julio de 2015–agosto de 2017. Asociación, no causa.')

# 7. Correlaciones de Spearman con la cancelación.
cor = correlaciones.sort_values('correlacion_spearman')
colores = [ROJO if v > 0 else AZUL for v in cor['correlacion_spearman']]
fig, ax = plt.subplots(figsize=(11, 6.5))
barras = ax.barh(cor['variable'], cor['correlacion_spearman'], color=colores, height=0.65)
ax.bar_label(barras, labels=[coma(v, 2) for v in cor['correlacion_spearman']],
             padding=4, color=TEXTO, fontsize=10)
ax.axvline(0, color='#555555', linewidth=0.8)
ax.set_xlim(-0.5, 0.5)
ax.set_title('Relación de cada variable con la cancelación')
ax.set_xlabel('Correlación de Spearman (de −1 a 1). Rojo: más cancelación; azul: menos')
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: coma(v)))
ax.grid(axis='x', color=REJILLA)
ax.set_axisbelow(True)
guardar('06_correlaciones_cancelacion.png',
        f'{miles(correlaciones["numero_reservas"].max())} reservas. Relación no significa causa.')

print('Seis gráficos guardados en la carpeta graficos.')
