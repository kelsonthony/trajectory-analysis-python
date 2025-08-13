import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from kmodes.kmodes import KModes
from datetime import datetime
import os

# ========== CONFIGURAÇÕES ==========
csv_path = "data/input/trajetoria_20250804_172758.csv"
output_dir = "data/output"
n_clusters = 5
valid_states = {"UCI", "UCA", "UCO", "UTI", "ENF", "ALT", "OBI"}

# ========== CARREGAR DADOS ==========
df = pd.read_csv(csv_path, sep=";", encoding="utf-8")
df = df.dropna(how='all')  # Remove completamente linhas vazias

print(f"✅ Arquivo carregado: {csv_path}")
print(f"🔢 Total de linhas no CSV: {len(df)}")

# ========== LIMPAR E VALIDAR ==========
valid_states = {"UCI", "UCA", "UCO", "UTI", "ENF", "ALT", "OBI"}

def is_invalid(x):
    x = str(x).strip().upper()
    return x not in valid_states

df_seq = df.drop(columns=["id"], errors="ignore")
df_seq_cleaned = df_seq.mask(df_seq.applymap(is_invalid))

linhas_invalidas = df_seq_cleaned.isnull().any(axis=1)
n_invalidas = linhas_invalidas.sum()

print(f"⚠️ Total de linhas descartadas por estados inválidos: {n_invalidas}")

df_valid = df_seq_cleaned[~linhas_invalidas].copy()
print(f"✅ Total de linhas válidas para clusterização: {len(df_valid)}")


# ========== KMODES ==========
km = KModes(n_clusters=n_clusters, init='Huang', n_init=5, verbose=1)
clusters = km.fit_predict(df_valid)

# ========== RESULTADO ==========
df_result = df_valid.copy()
df_result.insert(0, "cluster", clusters)

timestamp = datetime.now().strftime("%Y%m%d_%H%M")
csv_out = f"{output_dir}/Trajetoria_neonatos_cluster_{timestamp}.csv"
df_result.to_csv(csv_out, sep=";", index=False)
print(f"📁 Resultado salvo em: {csv_out}")

# ========== PLOT DISTRIBUIÇÃO ==========
cluster_counts = df_result["cluster"].value_counts().sort_index()
plt.figure(figsize=(8, 6))
bars = plt.bar(cluster_counts.index.astype(str), cluster_counts.values)
plt.xlabel("Cluster")
plt.ylabel("Número de trajetórias")
plt.title("Distribuição das Trajetórias por Cluster")
plt.grid(True, axis='y')

for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 5, yval, ha='center', va='bottom')

plot_out = f"{output_dir}/plot_distribuicao_geral_{timestamp}.png"
plt.savefig(plot_out, bbox_inches="tight")
plt.close()
print(f"📊 Gráfico salvo em: {plot_out}")
