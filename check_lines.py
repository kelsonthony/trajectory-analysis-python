import pandas as pd

# Carregar o CSV
df = pd.read_csv("data/input/trajetoria_20250804_172758.csv")

# Remover coluna 'id' se existir
df_seq = df.drop(columns=["id"], errors="ignore")

# Obter valores únicos
valores_unicos = pd.unique(df_seq.values.ravel())
valores_unicos = sorted(str(v).strip().upper() for v in valores_unicos)

print("📌 Valores únicos encontrados nas trajetórias:")
for v in valores_unicos:
    print(f"• '{v}'")
