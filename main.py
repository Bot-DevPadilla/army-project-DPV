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


#-----------------------------------------------------------------------
# First History: The bussiness of the war.

top_exporters = (army.groupby('Country')['ExportValue']
                 .sum()                       
                 .sort_values(ascending=True) 
                 .tail(10))                   


# TOP 10 Exporters
fig1, ax1 = plt.subplots(figsize=(10, 6))

barras = ax1.barh(y=top_exporters.index, width=top_exporters.values, 
                  color='#2ca02c', alpha=0.9, height=0.6)

ax1.bar_label(barras, fmt='%d', padding=5, color='#333333', fontsize=10, weight='bold')

ax1.set_title("The 10 'Lords of the war' 2012-2022", 
             fontsize=16, weight='bold', loc='left', pad=20)
ax1.set_xlabel("Total exports", fontsize=11, color='black')

for spine in ['top', 'right', 'bottom']:
    ax1.spines[spine].set_visible(False)
ax1.spines['left'].set_color('lightgray')

ax1.set_xticks([])
plt.tight_layout()
plt.savefig('q1_exports.png', dpi=300, bbox_inches='tight')


# Exports vs expedienture

top_10_nombres = top_exporters.tail(10).index.tolist()
army_top10 = army[army['Country'].isin(top_10_nombres)].copy()
fig2, ax2 = plt.subplots(figsize=(10, 6))

sns.scatterplot(
    data=army_top10,
    x='Money Expended',      
    y='ExportValue',         
    hue='Country',           
    size='ExportValue',      
    sizes=(50, 500),         
    alpha=0.8,
    edgecolor='gray',
    ax=ax2,

)
# 4. Estilismo
ax2.set_title("GDP vs Export (2012-2022)", 
              fontsize=16, weight='bold', loc='left', pad=15)
ax2.set_xlabel("Military Expenditure (% GDP Aprox)", fontsize=11, weight='bold')
ax2.set_ylabel("Value of the Anual exports", fontsize=11, weight='bold')

ax2.legend(bbox_to_anchor=(1.05, 1), loc='upper left', frameon=False)
ax2.grid(True, linestyle='--', alpha=0.3)
plt.tight_layout()
plt.savefig('q1_exportVexpenditure.png', dpi=300, bbox_inches='tight')


#-----------------------------------------------------------------------
# Second History: The Defense Dependency
# Question 2: Do the biggest military spenders rely on importing weapons?

dependency_data = army.groupby('Country').agg(
    Total_Expended=('Money Expended', 'mean'),
    Total_Imports=('ImportValue', 'mean')
).reset_index()

top_spenders = dependency_data.sort_values(by='Total_Expended', ascending=False).head(15)
top_spenders = top_spenders.sort_values(by='Total_Expended', ascending=True)

# --- Side-by-Side Horizontal Bar Chart ---
fig, axes = plt.subplots(1, 2, figsize=(14, 8), sharey=True)
fig.suptitle("The Defense Dependency: Military Expenditure vs. Arms Imports (2012-2022)", 
             fontsize=18, weight='bold', y=0.98)

# Panel 1 (Left): Total Military Expenditure
axes[0].barh(top_spenders['Country'], top_spenders['Total_Expended'], color='#c9302c', alpha=0.8)
axes[0].set_title("Total Military Expenditure", fontsize=14, weight='bold', color='#c9302c')
axes[0].set_xlabel("Money Expended", fontsize=11)
axes[0].invert_xaxis()  # Invert X axis so bars go from middle to left

# Panel 2 (Right): Total Arms Imports
axes[1].barh(top_spenders['Country'], top_spenders['Total_Imports'], color='#337ab7', alpha=0.8)
axes[1].set_title("Total Arms Imports", fontsize=14, weight='bold', color='#337ab7')
axes[1].set_xlabel("Import Value (TIV)", fontsize=11)

# Styling and cleaning up the axes
for ax in axes:
    ax.spines['top'].set_visible(False)
    ax.spines['bottom'].set_visible(False)
    ax.spines['left'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.grid(True, axis='x', linestyle='--', alpha=0.3)
    ax.tick_params(axis='y', labelsize=12) 
    plt.setp(ax.get_yticklabels(), weight='bold') # La forma correcta de poner la negrita

# Adjust layout so the country names in the middle have enough space
plt.subplots_adjust(wspace=0.05) 
plt.savefig('q2_defense_dependency.png', dpi=300, bbox_inches='tight')

#-----------------------------------------------------------------------
# Third History: The Peace and Spending Quadrants
# Question 3: Does higher military spending correlate with less peace globally?

import plotly.express as px

# 1. Agrupamos los datos: Hacemos la media de la década (2012-2022) para cada país.
# Así tenemos una "foto resumen" de los 10 años en un solo punto por país.
q3_data = army.groupby('Country').agg(
    Avg_Expended=('Money Expended', 'mean'),
    Avg_GPI=('GPI', 'mean'),    
    Avg_Imports=('ImportValue', 'mean') # Lo guardamos para mostrarlo al pasar el ratón
).reset_index()

# Limpiamos países que no tengan datos de GPI o Gasto para que no salgan errores
q3_data = q3_data.dropna(subset=['Avg_Expended', 'Avg_GPI'])

# Calculamos las medias globales para dibujar los cuadrantes
media_gasto_global = q3_data['Avg_Expended'].mean()
media_gpi_global = q3_data['Avg_GPI'].mean()

# 2. Creamos el Scatter Plot estático y limpio
fig_scatter = px.scatter(
    q3_data,
    x="Avg_GPI",
    y="Avg_Expended",
    hover_name="Country", # El nombre del país sale al pasar el ratón
    hover_data={
        "Avg_GPI": ':.2f',
        "Avg_Expended": ':.2f',
        "Avg_Imports": ':,'
    },
    title="Question 3: Military Spending vs. Global Peace Index (2012-2022 Averages)",
    labels={
        "Avg_GPI": "Global Peace Index (Higher = Less Peaceful)",
        "Avg_Expended": "Average Military Expenditure (% of GDP)"
    },
    template="plotly_white"
)



# Pintamos los puntos de un color neutro para que se vea limpio
fig_scatter.update_traces(marker=dict(size=10, color='#337ab7', line=dict(width=1, color='DarkSlateGrey')))

# 4. Guardamos el archivo interactivo
fig_scatter.write_html("q3_peace_scatter_quadrants.html")
print("Interactive scatter plot saved as 'q3_peace_scatter_quadrants.html'")

#-----------------------------------------------------------------------