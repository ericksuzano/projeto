# 📊 Dashboard de Análise de Doações de Produtos

Este é um dashboard interativo construído com **Python**, **Plotly** e **Dash**, projetado para analisar dados de doações de produtos. A aplicação permite que os usuários filtrem e visualizem dados de doações, entendam tendências de entrega (em Kg) e vejam projeções futuras.

<img width="1919" height="852" alt="image" src="https://github.com/user-attachments/assets/b57eaf47-1800-4170-a65d-5ca37c15f947" />

## 🚀 Recursos Principais

### **KPIs Dinâmicos**
4 cards no topo que se atualizam com base nos filtros selecionados:

- **Total Entregue (Kg)**
- **Total de Doações** (linhas no CSV)
- **Variedade de Produtos** (contagem única)
- **Média por Doação (Kg)**

### **Filtros Interativos**
Filtre todo o dashboard por:

- **Tipo de Produto** (Convencional ou Orgânico)
- **Mês da Doação**

### **5 Visualizações de Dados Detalhadas**

1. **Evolução Temporal**  
   Gráfico de linha mostrando o total de Kg entregue por dia, ordenado cronologicamente.  

2. **Distribuição por Tipo**  
   Gráfico de pizza mostrando a divisão de Kg entre produtos Convencionais e Orgânicos.

3. **Top 10 Produtos**  
   Gráfico de barras horizontais com os 10 produtos mais doados (em Kg).

4. **Comparativo Mensal**  
   Gráfico de barras mostrando o total de Kg entregue por mês.

5. **Projeção de Total Entregue**  
   Gráfico de linha com o crescimento acumulado de Kg entregues, incluindo projeção linear de 6 meses.

---

## 🛠️ Tecnologias Utilizadas

- **Python 3.x**
- **Dash (Plotly)** — criação do dashboard web e componentes interativos
- **Pandas** — carregamento, limpeza e manipulação dos dados
- **Numpy** — cálculos numéricos e variação aleatória para projeção

---

## 🏁 Como Executar o Projeto Localmente

Siga estas etapas para configurar e executar o projeto em sua máquina local.

---

### 1. Pré-requisitos

- Python **3.8+** instalado  
- **pip** (gerenciador de pacotes) instalado

---

### 2. Instalação

#### a. Clone o repositório:

```bash
git clone https://github.com/ericksuzano/projeto.git
cd projeto
```

#### b. Instale as dependências:
```bash
pip install pandas plotly dash numpy
```

### 3. Executando a Aplicação
```bash
python grafico_plotly.py
```
