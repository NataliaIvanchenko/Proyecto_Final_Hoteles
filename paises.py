# Nombres en español de los códigos de país más frecuentes (ISO 3166-1 alfa-3).
# Los códigos que no aparecen aquí se muestran tal cual.
# «CN» aparece en el original junto a «CHN» (China). No se unen porque la fuente
# no confirma que sean el mismo país; se muestra el código para que quede visible.
NOMBRES_PAISES = {
    'PRT': 'Portugal', 'GBR': 'Reino Unido', 'FRA': 'Francia', 'ESP': 'España',
    'DEU': 'Alemania', 'ITA': 'Italia', 'IRL': 'Irlanda', 'BEL': 'Bélgica',
    'BRA': 'Brasil', 'NLD': 'Países Bajos', 'USA': 'Estados Unidos', 'CHE': 'Suiza',
    'CN': 'CN (código sin confirmar)', 'CHN': 'China', 'AUT': 'Austria', 'SWE': 'Suecia',
    'POL': 'Polonia', 'ISR': 'Israel', 'RUS': 'Rusia', 'NOR': 'Noruega', 'ROU': 'Rumanía',
    'FIN': 'Finlandia', 'DNK': 'Dinamarca', 'AUS': 'Australia', 'AGO': 'Angola',
    'LUX': 'Luxemburgo', 'MAR': 'Marruecos', 'TUR': 'Turquía', 'HUN': 'Hungría',
    'ARG': 'Argentina', 'JPN': 'Japón', 'CZE': 'Chequia', 'IND': 'India',
    'KOR': 'Corea del Sur', 'GRC': 'Grecia', 'SRB': 'Serbia', 'DZA': 'Argelia',
    'HRV': 'Croacia', 'MEX': 'México', 'IRN': 'Irán', 'EST': 'Estonia',
    'Sin información': 'Sin información',
}


def nombre_pais(codigo):
    return NOMBRES_PAISES.get(codigo, codigo)
