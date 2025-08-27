"""
Dashboard de Trajetórias Neonatais (Dash + Plotly)

O app lê um CSV no formato “wide” (colunas por semana) contendo:
- Uma coluna de cluster (nomeada 'cluster' ou 'grupo')
- Colunas de semanas nomeadas apenas por dígitos (ex.: '1','2','3',...)

Cada célula de semana contém o 'Estado' do neonato naquela semana
(ex.: UTIN, UCINCo, UCINCa, Alta, Óbito, etc.).

O app:
1) Normaliza a coluna de cluster (renomeando 'grupo' -> 'cluster' e
   rotulando como 'Type X' para melhorar rótulos no dropdown).
2) Converte o dado para formato “longo” (Semana, Estado, cluster).
3) Agrega por Semana x Estado, calcula frequência e proporção.
4) Exibe um gráfico de área empilhada com a proporção de estados ao
   longo das semanas, filtrável por cluster.

Dependências principais: pandas, plotly, dash, dash_bootstrap_components.
"""

import pandas as pd
import plotly.express as px
import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc

# ========== Carregamento de dados ==========
# Caminho para o CSV. Ajuste conforme sua estrutura de pastas.
file_path = "data/input/Trajetoria_neonatos_cluster_k4_20250821_2204.csv"
df = pd.read_csv(file_path)

# Renomear coluna se necessário
# Muitos pipelines geram 'grupo' em R; aqui padronizamos para 'cluster'
# e aplicamos um rótulo mais amigável no dropdown (ex.: "Type 1").
if 'grupo' in df.columns:
    df = df.rename(columns={'grupo': 'cluster'})
    df['cluster'] = df['cluster'].apply(lambda x: f'Type {x}')

# ========== Transformar em formato longo ==========
# Identifica colunas de semanas: aqui assumimos que as colunas de semanas
# têm nomes apenas numéricos (e.g., '1', '2', '3', ...).
week_cols = [col for col in df.columns if col.isdigit()]

# Converte do formato “wide” (uma coluna por semana) para “long”
# (linhas com pares Semana/Estado), preservando o cluster.
df_long = df.melt(
    id_vars=['cluster'],
    value_vars=week_cols,
    var_name='Semana',
    value_name='Estado'
)

# Converte a semana para inteiro para ordenação correta no eixo X.
df_long['Semana'] = df_long['Semana'].astype(int)

# Opcional: tratar valores ausentes ou normalizar estados
# df_long['Estado'] = df_long['Estado'].fillna('Sem Registro')

# ========== Inicializar Dash ==========
# Usa Bootstrap para um visual limpo rapidamente.
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Dashboard de Trajetórias Neonatais"

# ========== Layout ==========
app.layout = dbc.Container(
    [
        html.H1("Trajetórias por Cluster", className="text-center my-4"),

        # Dropdown de seleção de cluster — alimentado dinamicamente
        dcc.Dropdown(
            id='cluster-dropdown',
            options=[{'label': c, 'value': c} for c in sorted(df_long['cluster'].unique())],
            value=sorted(df_long['cluster'].unique())[0],  # valor inicial
            className="mb-4"
        ),

        # Gráfico principal
        dcc.Graph(id='trajetoria-plot'),

        # Rodapé simples
        html.Div("Fonte: Análise R → Dashboard Python (Dash)",
                 className="text-end text-muted mt-4")
    ],
    fluid=True
)

# ========== Callback ==========
# Atualiza o gráfico sempre que o valor do dropdown mudar.
@app.callback(
    Output('trajetoria-plot', 'figure'),
    Input('cluster-dropdown', 'value')
)
def update_graph(cluster_value: str):
    # Filtra apenas o cluster selecionado
    filtered = df_long[df_long['cluster'] == cluster_value]

    # Conta quantos indivíduos estão em cada Estado por Semana
    dist = (
        filtered
        .groupby(['Semana', 'Estado'])
        .size()
        .reset_index(name='Freq')
    )

    # Para cada semana, soma as frequências para obter o total da semana
    total_por_semana = dist.groupby('Semana')['Freq'].transform('sum')

    # Calcula a proporção (Freq / total daquela semana)
    dist['Proporcao'] = dist['Freq'] / total_por_semana

    # Gráfico de área empilhada (proporção por Estado ao longo das semanas)
    fig = px.area(
        dist,
        x='Semana',
        y='Proporcao',
        color='Estado',
        title=f"Distribuição Semanal de Estados - {cluster_value}",
        labels={'Proporcao': 'Proporção', 'Semana': 'Semana'}
    )

    # Pequeno ajuste estético e de animação
    fig.update_layout(transition_duration=500, height=500)

    return fig

# ========== Execução ==========
if __name__ == '__main__':
    # debug=True ativa hot-reload durante o desenvolvimento
    app.run(debug=True)
