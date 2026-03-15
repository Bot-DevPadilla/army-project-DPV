# Author: Ángel Padilla Luzón

import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

pd.set_option('display.max_columns', None)

# Making sure that im just taking the data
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


# I select just the columns that im going to use
exportValues = exportValues.drop(columns=['2012-2022','Percentage', 'Sum total years', 'Percentage of total'])
importValues = importValues.drop(columns=['2012-2022','Percentage', 'Sum total years', 'Percentage of total'])
gpi = gpi.drop(columns=['iso3c','2008','2009','2010','2011'])
militaryExpend = militaryExpend[['Country Name','2012','2013','2014','2015','2016','2017','2018','2019','2020','2021','2022']]

# Puting the same name in the first column
exportValues = exportValues.rename(
    columns={'Exports by': 'Country'}
)

importValues = importValues.rename(
    columns={'Recipient': 'Country'}
)

militaryExpend = militaryExpend.rename(
    columns={'Country Name': 'Country'}
)

traductor_nombres = {
    'Russian Federation': 'Russia',
    'United States of America': 'United States',
    'Korea, Rep.': 'South Korea',
    'Egypt, Arab Rep.': 'Egypt',
    'Iran, Islamic Rep.': 'Iran',
    'Syrian Arab Republic': 'Syria',
    'Venezuela, RB': 'Venezuela',
    'Turkiye': 'Turkey'
}

gpi['Country'] = gpi['Country'].replace(traductor_nombres)
militaryExpend['Country'] = militaryExpend['Country'].replace(traductor_nombres)
importValues['Country'] = importValues['Country'].replace(traductor_nombres)

# Melting the data frames to make it easist for the merge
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

#Merging the dataframes to one
df_merge_1 = pd.merge(export_melted, import_melted, on=['Country', 'Year'], how='outer')
df_merge_2 = pd.merge(df_merge_1, gpi_melted, on=['Country', 'Year'], how='outer')
army = pd.merge(df_merge_2, expend_melted, on=['Country', 'Year'], how='outer')

army = army.dropna()
army['Year'] = pd.to_numeric(army['Year'])

army = army[~army['Country'].isin(['unknown supplier(s)', 'Europe', 'Middle East', 'Africa', 'Americas', 'Asia', 'Oceania', 'World'])]
# ==========================================
# HISTORIA 1: EL NEGOCIO DE LA GUERRA (Exportadores)
# ==========================================

# 1. Preparación de datos: Agrupamos por país y sumamos todas sus exportaciones de la década
# Luego las ordenamos y nos quedamos con el Top 10
top_exporters = (army.groupby('Country')['ExportValue']
                 .sum()                       # Sumamos la década
                 .sort_values(ascending=True) # Ascendente para que el #1 quede arriba en la gráfica
                 .tail(10))                   # Nos quedamos los 10 con más volumen

# ==========================================
# GRÁFICO 1.1: BARRAS HORIZONTALES (Top 10)
# ==========================================
fig1, ax1 = plt.subplots(figsize=(10, 6))
# Dibujamos las barras horizontales con un verde sólido
barras = ax1.barh(y=top_exporters.index, width=top_exporters.values, 
                  color='#2ca02c', alpha=0.9, height=0.6)
# El toque "pro": Ponemos los números exactos al final de cada barra
ax1.bar_label(barras, fmt='%d', padding=5, color='#333333', fontsize=10, weight='bold')
# Estilismo y limpieza visual
ax1.set_title("Los 10 'Señores de la Guerra'\n(Billonés de SIPRI TIV Exportados: 2012-2022)", 
             fontsize=16, weight='bold', loc='left', pad=20)
ax1.set_xlabel("Volumen Total Exportado", fontsize=11, color='gray')
# Limpiamos todos los bordes para un look minimalista
for spine in ['top', 'right', 'bottom']:
    ax1.spines[spine].set_visible(False)
ax1.spines['left'].set_color('lightgray')
# Quitamos también las marcas del eje X (ya que tenemos los números en las barras no nos hacen falta)
ax1.set_xticks([])
plt.tight_layout()
plt.savefig('grafico_1_barras_exportadores.png', dpi=300, bbox_inches='tight')
# ==========================================
# GRÁFICO 1.2: SCATTER PLOT SEABORN (Esfuerzo Interno vs Ventas, Top 5)
# ==========================================
# 1. Filtramos el DataFrame original para quedarnos solo con el Top 5
# Queremos los datos año a año, no la suma, para ver cruce de variables
top_5_nombres = top_exporters.tail(5).index.tolist()
army_top5 = army[army['Country'].isin(top_5_nombres)].copy()
# 2. Creamos un nuevo lienzo
fig2, ax2 = plt.subplots(figsize=(10, 6))
# 3. Dibujamos con Seaborn (que es mil veces más fácil para agrupar variables)
sns.scatterplot(
    data=army_top5,
    x='Money Expended',      # Gasto propio
    y='ExportValue',         # Lo que venden
    hue='Country',           # Distinto color para cada país
    size='ExportValue',      # Burbujas más grandes si exportan más ese año
    sizes=(50, 500),         # Rango mínimo y máximo del tamaño de la burbuja
    alpha=0.8,
    edgecolor='gray',
    ax=ax2
)
# 4. Estilismo
ax2.set_title("Esfuerzo Militar Interno vs Éxito de Exportación (2012-2022)", 
              fontsize=16, weight='bold', loc='left', pad=15)
ax2.set_xlabel("Gasto Militar (% del PIB aproximado)", fontsize=11, weight='bold')
ax2.set_ylabel("Valor de las Exportaciones Anuales", fontsize=11, weight='bold')
# Colocamos la leyenda fuera de la caja para que no tape las burbujas
ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left', frameon=False)
ax2.grid(True, linestyle='--', alpha=0.3)
plt.tight_layout()
plt.savefig('grafico_2_scatter_esfuerzo_vs_ventas.png', dpi=300, bbox_inches='tight')