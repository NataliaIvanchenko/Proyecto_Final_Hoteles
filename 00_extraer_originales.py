from pathlib import Path
import zipfile

# Recuperar el CSV original desde el ZIP, sin modificar su contenido.
carpeta = Path(__file__).resolve().parent.parent
originales = carpeta / 'datos/originales'

with zipfile.ZipFile(originales / 'hotels.zip') as archivo:
    archivo.extract('hotels.csv', originales)

ruta = originales / 'hotels.csv'
print('Archivo recuperado:', ruta)
print('Tamaño en bytes:', f'{ruta.stat().st_size:,}'.replace(',', '.'))
