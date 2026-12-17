from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from paises import nombre_pais

# 1. Preparar los resúmenes mensuales que alimentan las fórmulas del dashboard.
carpeta = Path(__file__).resolve().parent.parent
datos = pd.read_csv(carpeta / 'datos/limpios/reservas_hoteles_2015_2017.csv')
datos = datos[datos['incluida_analisis']].copy()
datos['periodo'] = pd.to_datetime(datos['mes']).dt.strftime('%Y-%m')
ambos = datos.copy()
ambos['hotel'] = 'Ambos hoteles'
todos = pd.concat([datos, ambos])

filas = []
for (periodo, hotel), grupo in todos.groupby(['periodo', 'hotel']):
    realizadas = grupo[grupo['estancia_realizada']]
    fila = {
        'Clave': f'{periodo}|{hotel}', 'Periodo': periodo, 'Hotel': hotel,
        'Reservas': len(grupo), 'Canceladas': int(grupo['cancelada'].sum()),
        'Estancias realizadas': len(realizadas),
        'Noches vendidas': int(realizadas['noches_vendidas'].sum()),
        'Ingreso estimado': round(realizadas['ingreso_estimado'].sum(), 2),
    }
    top = realizadas['pais'].value_counts().head(10)
    for i in range(10):
        fila[f'País {i + 1}'] = nombre_pais(top.index[i]) if i < len(top) else ''
        fila[f'Estancias {i + 1}'] = int(top.iloc[i]) if i < len(top) else ''
    filas.append(fila)
mensual = pd.DataFrame(filas).sort_values(['Hotel', 'Periodo']).reset_index(drop=True)

# Comprobar que coincide con el análisis descriptivo.
evolucion = pd.read_csv(carpeta / 'resultados/evolucion_mensual.csv')
assert mensual['Reservas'].sum() == evolucion['reservas'].sum()
assert abs(mensual['Ingreso estimado'].sum() - evolucion['ingreso_estimado'].sum()) < 1
assert len(mensual) == 78

# 2. Estilos.
FUENTE = 'Arial'
titulo = Font(name=FUENTE, size=18, bold=True, color='191919')
subtitulo = Font(name=FUENTE, size=10, color='666666')
etiqueta = Font(name=FUENTE, size=10, bold=True, color='666666')
normal = Font(name=FUENTE, size=10, color='191919')
cifra = Font(name=FUENTE, size=20, bold=True, color='1757AC')
cabecera = Font(name=FUENTE, size=10, bold=True, color='FFFFFF')
amarillo = PatternFill('solid', start_color='FFFF00')
azul = PatternFill('solid', start_color='257DE0')
gris = PatternFill('solid', start_color='F2F2F2')
borde = Border(bottom=Side(style='thin', color='D0D0D0'))

libro = Workbook()
panel = libro.active
panel.title = 'Dashboard'
hoja = libro.create_sheet('Datos mensuales')
notas = libro.create_sheet('Notas')

# 3. Hoja de datos mensuales (valores calculados en Python).
hoja.append(list(mensual.columns))
for fila in mensual.itertuples(index=False):
    hoja.append(list(fila))
for celda in hoja[1]:
    celda.font = cabecera
    celda.fill = azul
for fila in hoja.iter_rows(min_row=2):
    for celda in fila:
        celda.font = normal
for col in ['D', 'E', 'F', 'G']:
    for celda in hoja[col][1:]:
        celda.number_format = '#,##0'
for celda in hoja['H'][1:]:
    celda.number_format = '#,##0.00'
hoja.column_dimensions['A'].width = 28
hoja.column_dimensions['C'].width = 16
for col in 'DEFGH':
    hoja.column_dimensions[col].width = 15
hoja.freeze_panes = 'D2'
ultima = len(mensual) + 1
rango = lambda col: f"'Datos mensuales'!${col}$2:${col}${ultima}"

# 4. Dashboard: filtros.
panel.sheet_view.showGridLines = False
anchos = {'A': 2, 'B': 26, 'C': 16, 'D': 3, 'E': 26, 'F': 16, 'G': 3, 'H': 26, 'I': 18}
for col, ancho in anchos.items():
    panel.column_dimensions[col].width = ancho

panel['B2'] = 'Reservas en dos hoteles de Portugal'
panel['B2'].font = titulo
panel['B3'] = ('Julio de 2015–agosto de 2017 | Hotel de ciudad (Lisboa) y hotel resort (Algarve) | '
               '119.210 reservas analizadas')
panel['B3'].font = subtitulo

for celda, texto in [('B5', 'Año'), ('E5', 'Mes (1-12)'), ('H5', 'Hotel')]:
    panel[celda] = texto
    panel[celda].font = etiqueta
    panel[celda].alignment = Alignment(horizontal='right')
panel['C5'] = 2016
panel['F5'] = 8
panel['I5'] = 'Ambos hoteles'
for celda in ['C5', 'F5', 'I5']:
    panel[celda].fill = amarillo
    panel[celda].font = Font(name=FUENTE, size=11, bold=True)
    panel[celda].alignment = Alignment(horizontal='center')
panel['B6'] = 'Cambia las celdas amarillas. Hay datos de 07/2015 a 08/2017.'
panel['B6'].font = subtitulo

validaciones = [('C5', '"2015,2016,2017"'), ('F5', '"1,2,3,4,5,6,7,8,9,10,11,12"'),
                ('I5', '"Ambos hoteles,Hotel de ciudad,Hotel resort"')]
for celda, lista in validaciones:
    dv = DataValidation(type='list', formula1=lista, allow_blank=False)
    panel.add_data_validation(dv)
    dv.add(celda)

# Celdas de cálculo: clave elegida y su fila en «Datos mensuales» (0 = sin datos).
panel['B46'] = 'Cálculos internos'
panel['B46'].font = etiqueta
panel['B47'] = 'Clave elegida'
panel['C47'] = '=$C$5&"-"&TEXT($F$5,"00")&"|"&$I$5'
panel['B48'] = 'Fila en Datos mensuales'
panel['C48'] = f'=IFERROR(MATCH($C$47,{rango("A")},0),0)'
for celda in ['B47', 'B48', 'C47', 'C48']:
    panel[celda].font = subtitulo

panel['B7'] = '=IF($C$48=0,"Sin datos para este mes y año","Datos de "&TEXT($F$5,"00")&"/"&$C$5&" · "&$I$5)'
panel['B7'].font = Font(name=FUENTE, size=11, bold=True, color='1757AC')

# 5. Indicadores (dos filas de tres).
def dato(col):
    return f'INDEX({rango(col)},$C$48)'

indicadores = [
    ('B9', 'Reservas', f'=IF($C$48=0,"–",{dato("D")})', '#,##0'),
    ('E9', 'Tasa de cancelación', f'=IF($C$48=0,"–",{dato("E")}/{dato("D")})', '0.0%'),
    ('H9', 'Estancias realizadas', f'=IF($C$48=0,"–",{dato("F")})', '#,##0'),
    ('B12', 'Noches vendidas', f'=IF($C$48=0,"–",{dato("G")})', '#,##0'),
    ('E12', 'Precio medio por noche', f'=IF($C$48=0,"–",IF({dato("G")}=0,"–",{dato("H")}/{dato("G")}))', '#,##0.00'),
    ('H12', 'Ingreso estimado', f'=IF($C$48=0,"–",{dato("H")})', '#,##0'),
]
for celda, nombre, formula, formato in indicadores:
    col, fila = celda[0], int(celda[1:])
    panel[celda] = nombre
    panel[celda].font = etiqueta
    valor = panel[f'{col}{fila + 1}']
    valor.value = formula
    valor.font = cifra
    valor.number_format = formato
    valor.alignment = Alignment(horizontal='left')
    for c in [panel[celda], valor]:
        c.fill = gris
panel['B14'] = ('Precio e ingreso en la unidad del original (la fuente no indica la moneda). '
                'Las no presentadas cuentan como canceladas.')
panel['B14'].font = subtitulo

# 6. Top 10 países del mes elegido.
panel['B16'] = 'Top 10 países de origen'
panel['C16'] = 'Estancias'
for celda in ['B16', 'C16']:
    panel[celda].font = cabecera
    panel[celda].fill = azul
for i in range(10):
    fila = 17 + i
    col_pais = hoja.cell(row=1, column=9 + 2 * i).column_letter
    col_num = hoja.cell(row=1, column=10 + 2 * i).column_letter
    panel[f'B{fila}'] = f'=IF($C$48=0,"",{i + 1}&". "&{dato(col_pais)})'
    panel[f'C{fila}'] = f'=IF($C$48=0,"",{dato(col_num)})'
    panel[f'B{fila}'].font = normal
    panel[f'C{fila}'].font = normal
    panel[f'C{fila}'].number_format = '#,##0'
    panel[f'B{fila}'].border = borde
    panel[f'C{fila}'].border = borde

# 7. Tabla del año elegido para el gráfico (meses sin datos quedan en blanco).
panel['E16'] = 'Mes del año elegido'
panel['F16'] = 'Realizadas'
panel['G16'] = ''
panel['H16'] = 'Canceladas o no presentadas'
panel['I16'] = 'Tasa de cancelación'
for celda in ['E16', 'F16', 'H16', 'I16']:
    panel[celda].font = cabecera
    panel[celda].fill = azul
for mes in range(1, 13):
    fila = 16 + mes
    clave = f'$C$5&"-"&TEXT({mes},"00")&"|"&$I$5'
    pos = f'MATCH({clave},{rango("A")},0)'
    panel[f'E{fila}'] = f'{mes:02d}'
    panel[f'F{fila}'] = f'=IFERROR(INDEX({rango("F")},{pos}),"")'
    panel[f'H{fila}'] = f'=IFERROR(INDEX({rango("E")},{pos}),"")'
    panel[f'I{fila}'] = f'=IFERROR(INDEX({rango("E")},{pos})/INDEX({rango("D")},{pos}),"Sin datos")'
    for col in 'EFHI':
        panel[f'{col}{fila}'].font = normal
        panel[f'{col}{fila}'].border = borde
    panel[f'F{fila}'].number_format = '#,##0'
    panel[f'H{fila}'].number_format = '#,##0'
    panel[f'I{fila}'].number_format = '0.0%'
    panel[f'E{fila}'].alignment = Alignment(horizontal='center')

grafico = BarChart()
grafico.type = 'col'
grafico.grouping = 'stacked'
grafico.overlap = 100
grafico.gapWidth = 60
grafico.title = 'Reservas por mes del año y hotel elegidos'
grafico.y_axis.title = 'Reservas'
grafico.x_axis.title = 'Mes'
for col in ['F', 'H']:
    serie = Reference(panel, min_col=panel[f'{col}16'].column, min_row=16, max_row=28)
    grafico.add_data(serie, titles_from_data=True)
grafico.set_categories(Reference(panel, min_col=5, min_row=17, max_row=28))
grafico.series[0].graphicalProperties.solidFill = '257DE0'
grafico.series[1].graphicalProperties.solidFill = 'F47230'
grafico.roundedCorners = False
grafico.legend.position = 'b'
grafico.legend.overlay = False
grafico.title.overlay = False
grafico.x_axis.title.overlay = False
grafico.y_axis.title.overlay = False
grafico.x_axis.delete = False
grafico.y_axis.delete = False
grafico.y_axis.numFmt = '#,##0'
grafico.y_axis.majorGridlines = None
grafico.height = 8.5
grafico.width = 24
panel.add_chart(grafico, 'B30')

# 8. Hoja de notas.
textos = [
    'Notas del dashboard',
    '',
    'Fuente: Antonio, N., de Almeida, A. y Nunes, L. (2019). Hotel booking demand datasets. '
    'Data in Brief, 22, 41-49. https://doi.org/10.1016/j.dib.2018.11.126 (licencia CC BY 4.0).',
    'Copia utilizada: TidyTuesday 2020-02-11 (hotels.csv), que une los dos archivos originales H1 y H2.',
    '',
    'Cada fila de la hoja «Datos mensuales» resume un mes de llegada y un hotel (o ambos).',
    'Los valores de esa hoja se calculan con scripts/07_crear_dashboard.py a partir de los datos limpios.',
    'El dashboard funciona sin ejecutar Python. Recalcular los CSV no actualiza el libro: hay que volver a ejecutar el script 07.',
    '',
    'Definiciones',
    '· Reservas: todas las reservas con llegada en el mes, salvo 180 sin ningún huésped (incoherentes).',
    '· Tasa de cancelación: canceladas o no presentadas / reservas.',
    '· Estancias realizadas: reservas con estado Check-Out.',
    '· Noches vendidas: noches de las estancias realizadas.',
    '· Ingreso estimado: precio medio por noche (ADR) × noches, solo en estancias realizadas. '
    'Es una estimación del ingreso de alojamiento, no la facturación real.',
    '· Precio medio por noche: ingreso estimado / noches vendidas.',
    '· Top 10 países: países de origen con más estancias realizadas en ese mes.',
    '',
    'Limitaciones',
    '· La fuente no indica la moneda del ADR.',
    '· El original contiene 31.994 filas idénticas a otra. Sin identificador de reserva no se puede '
    'confirmar si son duplicados; se conservan. Ver README e informe final.',
]
for i, texto in enumerate(textos, start=1):
    notas[f'A{i}'] = texto
    notas[f'A{i}'].font = titulo if i == 1 else (etiqueta if texto in ('Definiciones', 'Limitaciones') else normal)
notas.column_dimensions['A'].width = 140

panel.page_setup.orientation = 'landscape'
panel.page_setup.fitToWidth = 1
panel.page_setup.fitToHeight = 0
panel.sheet_properties.pageSetUpPr.fitToPage = True

salida = carpeta / 'dashboard'
salida.mkdir(exist_ok=True)
libro.save(salida / 'Dashboard_hoteles.xlsx')
print('Dashboard guardado:', salida / 'Dashboard_hoteles.xlsx')
