import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

pd.set_option('display.max_columns', None)

exportValues = pd.read_csv(
    'Databases/export-values_2012-2022.csv',
    skiprows = 9,
    keep_default_na = True)

importValues = pd.read_csv(
    'Databases/import-values_2012-2022.csv',
    skiprows = 9,
    keep_default_na = True)

gpi = pd.read_csv('Databases/global_peace_index.csv')

militaryExpend = pd.read_csv(
    'Databases/Military-expenditure_1960-2024.csv',
    skiprows = 4,
    keep_default_na = True)

exportValues = exportValues.drop(columns=['2012-2022','Percentage', 'Sum total years', 'Percentage of total'])
importValues = importValues.drop(columns=['2012-2022','Percentage', 'Sum total years', 'Percentage of total'])
gpi = gpi.drop(columns=['iso3c','2008','2009','2010','2011'])
militaryExpend = militaryExpend[['Country Name','2012','2013','2014','2015','2016','2017','2018','2019','2020','2021','2022']]

exportValues = exportValues.rename(
    columns={'Exports by': 'Country'}
)

importValues = importValues.rename(
    columns={'Recipient': 'Country'}
)

militaryExpend = militaryExpend.rename(
    columns={'Country Name': 'Country'}
)

export_melted = exportValues.melt(
    id_vars = ['Country'],
    var_name = 'Year',
    value_name = 'ExportValue'
)

import_melted = importValues.melt(
    id_vars = ['Country'],
    var_name = 'Year',
    value_name = 'ImportValue'
)

gpi_melted = gpi.melt(
    id_vars = ['Country'],
    var_name = 'Year',
    value_name = 'GPI'
)

expend_melted = militaryExpend.melt(
    id_vars = ['Country'],
    var_name = 'Year',
    value_name = 'Money Expended'
)

df_merge_1 = pd.merge(export_melted, import_melted, on=['Country', 'Year'], how='outer')
df_merge_2 = pd.merge(df_merge_1, gpi_melted, on=['Country', 'Year'], how='outer')
army = pd.merge(df_merge_2, expend_melted, on=['Country', 'Year'], how='outer')

army = army.dropna()

army['Year'] = pd.to_numeric(army['Year'])


# ==========================================
# CÓDIGO DE VISUALIZACIÓN DE PRUEBA
# ==========================================

import matplotlib.pyplot as plt

# 1. Filtramos los datos para un año concreto (por ejemplo, el último: 2022)
# Esto evita que los países aparezcan 10 veces en el mismo gráfico
army_2022 = army[army['Year'] == 2022].copy()

# 2. Creamos la figura (el lienzo vacío) y un objeto 'ax' (el gráfico en sí)
fig, ax = plt.subplots(figsize=(12, 8)) # figsize le da un tamaño ancho y legible

# 3. Dibujamos el Scatter Plot (Gráfico de dispersión)
# X = Gastos Militares | Y = Exportaciones de Armas | c (Color) = Índice de Paz (Valores más altos = más rojo/menos paz)
scatter = ax.scatter(
    x=army_2022['Money Expended'], 
    y=army_2022['ExportValue'],
    c=army_2022['GPI'], 
    cmap='coolwarm',     # Un mapa de colores que va de azul (pacífico) a rojo (conflicto)
    s=100,               # Tamaño base de las burbujas
    alpha=0.8,           # Transparencia para ver puntos superpuestos
    edgecolors='white',  # Un borde blanco sutil para los puntos
    linewidth=1
)

# 4. Añadimos algo de contexto y mejoras visuales
ax.set_title('Relación entre Gasto Militar, Exportación de Armas y Paz Global (Año 2022)', fontsize=14, pad=15)
ax.set_xlabel('Gasto Militar (% del PIB, aprox)', fontsize=12)
ax.set_ylabel('Valor de Exportaciones de Armas (Millones)', fontsize=12)

# Añadimos una cuadrícula de fondo para leer mejor los valores
ax.grid(True, linestyle='--', alpha=0.5)

# Añadimos una barra lateral que explique qué significa el color
cbar = plt.colorbar(scatter)
cbar.set_label('Índice de Paz Global (GPI) - Rojo es peor', rotation=270, labelpad=20)

# Opcional: Anotamos a mano un par de países interesantes del dataset (como ejemplo)
for pais in ['United States', 'Russia', 'France', 'Spain', 'China']:
    row = army_2022[army_2022['Country'] == pais]
    if not row.empty:
        # Pinta su nombre al lado de su puntito (añadiendo un mini espacio en x e y para que no lo pise)
        plt.annotate(
            pais,
            (row['Money Expended'].values[0] + 0.1, row['ExportValue'].values[0] + 50),
            fontsize=9, weight='bold'
        )

# 5. ¡Pinta!
plt.tight_layout() # Asegura que los márgenes se adaptan solos
plt.savefig('grafico_2022.png', dpi=300, bbox_inches='tight')

