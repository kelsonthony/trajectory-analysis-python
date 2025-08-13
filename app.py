import pandas as pd
import plotly.express as px
import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc

# ========== Carregamento de dados ==========
file_path = "data/input/Trajetoria_neonatos_cluster_20250726_1812.csv"
df = pd.read_csv(file_path)

# Renomear coluna se necessário
if 'grupo' in df.columns:
    df = df.rename(columns={'grupo': 'cluster'})
    df['cluster'] = df['cluster'].apply(lambda x: f'Type {x}')

# ========== Transformar em formato longo ==========
week_cols = [col for col in df.columns if col.isdigit()]
df_long = df.melt(id_vars=['cluster'], value_vars=week_cols,
                  var_name='Semana', value_name='Estado')
df_long['Semana'] = df_long['Semana'].astype(int)

# ========== Inicializar Dash ==========
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Dashboard de Trajetórias Neonatais"

# ========== Layout ==========
app.layout = dbc.Container([
    html.H1("Trajetórias por Cluster", className="text-center my-4"),

    dcc.Dropdown(
        id='cluster-dropdown',
        options=[{'label': c, 'value': c} for c in sorted(df_long['cluster'].unique())],
        value=sorted(df_long['cluster'].unique())[0],
        className="mb-4"
    ),

    dcc.Graph(id='trajetoria-plot'),

    html.Div("Fonte: Análise R → Dashboard Python (Dash)", className="text-end text-muted mt-4")
], fluid=True)

# ========== Callback ==========
@app.callback(
    Output('trajetoria-plot', 'figure'),
    Input('cluster-dropdown', 'value')
)
def update_graph(cluster_value):
    filtered = df_long[df_long['cluster'] == cluster_value]
    dist = (filtered.groupby(['Semana', 'Estado'])
                    .size()
                    .reset_index(name='Freq'))

    total_por_semana = dist.groupby('Semana')['Freq'].transform('sum')
    dist['Proporcao'] = dist['Freq'] / total_por_semana

    fig = px.area(dist, x='Semana', y='Proporcao', color='Estado',
                  title=f"Distribuição Semanal de Estados - {cluster_value}",
                  labels={'Proporcao': 'Proporção', 'Semana': 'Semana'})
    fig.update_layout(transition_duration=500, height=500)
    return fig

# ========== Execução ==========
if __name__ == '__main__':
    app.run(debug=True)

