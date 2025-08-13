# Dashboard de Trajetórias Neonatais (Dash + Plotly)

Visualização interativa das trajetórias semanais de recém-nascidos por **cluster**.  
O app permite selecionar um cluster e observar, ao longo das semanas, a **proporção** de indivíduos em cada **estado** (ex.: UTIN, UCINCo, UCINCa, Alta, Óbito, etc.) por meio de um gráfico de **área empilhada**.

## ✨ O que este app faz

1. **Lê um CSV** no formato “wide” (uma coluna por semana).
2. **Padroniza o nome do cluster** (`grupo` → `cluster`) e melhora os rótulos (ex.: `Type 1`).
3. **Transforma para formato “longo”** com colunas: `cluster`, `Semana`, `Estado`.
4. **Agrega por Semana x Estado** para calcular:
   - `Freq`: contagem de indivíduos naquele estado na semana.
   - `Proporcao`: `Freq / total` de indivíduos naquela semana.
5. **Exibe um gráfico interativo** (Plotly) em um app **Dash** com tema **Bootstrap**.

---

## 📁 Estrutura esperada do CSV

- Uma coluna `cluster` (ou `grupo`, que será renomeada para `cluster`).
- Colunas de semanas nomeadas **apenas com dígitos** (`"1"`, `"2"`, `"3"`, ...).
- As células das colunas de semana contêm o **Estado** do neonato naquela semana (strings).

### Exemplo mínimo (wide):

| cluster | 1      | 2      | 3       |
|--------:|--------|--------|---------|
| Type 1  | UTIN   | UCINCo | UCINCo  |
| Type 1  | UTIN   | UTIN   | UCINCa  |
| Type 2  | UCINCo | UCINCo | Alta    |

> Se sua coluna vier como `grupo`, o app renomeia automaticamente para `cluster` e rotula como `Type X`.

---

## 🚀 Como executar

### 1) Criar e ativar um ambiente (opcional, recomendado)

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
