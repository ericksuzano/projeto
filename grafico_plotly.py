import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output
import numpy as np
from datetime import datetime, timedelta

# Ler o arquivo CSV com 5 meses de dados
df = pd.read_csv('produtos_doados1.csv') 

# Processamento dos dados
df['Data da Doação'] = pd.to_datetime(df['Data da Doação'])
df['Quantidade Entregue'] = pd.to_numeric(df['Quantidade Entregue'], errors='coerce')

# Formatar datas no padrão brasileiro
df['Mês-Ano'] = df['Data da Doação'].dt.strftime('%m/%Y')
df['Data Formatada'] = df['Data da Doação'].dt.strftime('%d/%m/%Y')
df['Tipo'] = df['Produto/Tipo'].str.extract(r'(CONVENCIONAL|ORGÂNICO)')

# Lógica de dados para a projeção: Quantidade Entregue ACUMULADA
df_agrupado_mes = df.groupby('Mês-Ano')['Quantidade Entregue'].sum().reset_index()
# Ordenar por data para o cálculo cumulativo
df_agrupado_mes['Mês-Ano-DT'] = pd.to_datetime(df_agrupado_mes['Mês-Ano'] + '/01', format='%m/%Y/%d')
df_agrupado_mes = df_agrupado_mes.sort_values('Mês-Ano-DT')
# Calcular a soma cumulativa
df_agrupado_mes['Qtd Acumulada'] = df_agrupado_mes['Quantidade Entregue'].cumsum()
df_projecao_data = df_agrupado_mes.copy()


# Inicializar o app Dash com CSS local
app = Dash(__name__, external_stylesheets=['style.css'])

# Função helper para formatar em KG
def formatar_kg(valor):
    # Formata como "1.234,56 Kg"
    return f"{valor:,.2f} Kg".replace(",", "X").replace(".", ",").replace("X", ".")

# Função helper para formatar número (milhar)
def formatar_num(valor):
    # Formata como "1.234"
    return f"{valor:,.0f}".replace(",", ".")

# Layout do dashboard
app.layout = html.Div([
    html.Div([
        html.H1("📊 Dashboard de Doações de Produtos", className="header-title"),
        html.P("Análise completa das doações realizadas", className="header-subtitle")
    ], className="header"),
    
    html.Div([
        # [MUDANÇA] Card 1 - ID Adicionado, H3 e P removidos (serão preenchidos pelo callback)
        html.Div([html.Div(
            id='kpi-total-kg',
            className="card card-total"
            # O conteúdo (H3 e P) será inserido pelo callback
        )], className="card-column"),
        
        # [MUDANÇA] Card 2 - ID Adicionado
        html.Div([html.Div(
            id='kpi-total-doacoes',
            className="card card-donations"
        )], className="card-column"),
        
        # [MUDANÇA] Card 3 - ID Adicionado
        html.Div([html.Div(
            id='kpi-tipos-produtos',
            className="card card-products"
        )], className="card-column"),
        
        # [MUDANÇA] Card 4 - ID Adicionado
        html.Div([html.Div(
            id='kpi-media-kg',
            className="card card-months"
        )], className="card-column"),
    ], className="cards-row"),
    
    # Filtros
    html.Div([
        html.Div([html.Label("Selecione o Tipo de Produto:", className="filter-label"),
            dcc.Dropdown(
                id='tipo-filter',
                options=[{'label': 'Todos', 'value': 'all'}] + [{'label': tipo, 'value': tipo} for tipo in df['Tipo'].dropna().unique()],
                value='all',
                clearable=False,
                className="dropdown"
            )
        ], className="filter-container"),
        
        html.Div([html.Label("Selecione o Mês:", className="filter-label"),
            dcc.Dropdown(
                id='mes-filter',
                options=[{'label': 'Todos', 'value': 'all'}] + [{'label': mes, 'value': mes} for mes in sorted(df['Mês-Ano'].unique(), key=lambda x: (int(x.split('/')[1]), int(x.split('/')[0])))],
                value='all',
                clearable=False,
                className="dropdown"
            )
        ], className="filter-container"),
    ], className="filters-row"),
    
    # Linha 1 de Gráficos
    html.Div([
        html.Div([html.Div([
            html.Div("📈 Evolução Temporal das Doações", className="graph-title"),
            dcc.Graph(id='line-chart')
        ], className="graph-container")], className="graph-column"),
        
        html.Div([html.Div([
            html.Div("🥧 Distribuição por Tipo", className="graph-title"),
            dcc.Graph(id='pie-chart')
        ], className="graph-container")], className="graph-column"),
    ], className="graphs-row"),
    
    # Linha 2 de Gráficos
    html.Div([
        html.Div([html.Div([
            html.Div("📊 Top 10 Produtos", className="graph-title"),
            dcc.Graph(id='bar-chart')
        ], className="graph-container")], className="graph-column"),
        
        html.Div([html.Div([
            html.Div("📅 Comparativo Mensal", className="graph-title"),
            dcc.Graph(id='monthly-chart')
        ], className="graph-container")], className="graph-column"),
    ], className="graphs-row"),
    
    # Linha 3 de Gráficos (Projeção)
    html.Div([html.Div([
        html.Div("📈 Projeção: Total Entregue (Acumulado)", className="graph-title"),
        dcc.Graph(id='qtd-acumulada-proj-chart')
    ], className="graph-container full-width")], className="graphs-row"),
    
], className="app-container")


# Callbacks
@app.callback(
    [# [MUDANÇA] 4 Saídas de KPI adicionadas
     Output('kpi-total-kg', 'children'),
     Output('kpi-total-doacoes', 'children'),
     Output('kpi-tipos-produtos', 'children'),
     Output('kpi-media-kg', 'children'),
     # Saídas dos 5 gráficos
     Output('line-chart', 'figure'),
     Output('pie-chart', 'figure'),
     Output('bar-chart', 'figure'),
     Output('monthly-chart', 'figure'),
     Output('qtd-acumulada-proj-chart', 'figure')],
    [Input('tipo-filter', 'value'),
     Input('mes-filter', 'value')]
)
def update_graphs(tipo_selecionado, mes_selecionado):
    filtered_df = df.copy()
    if tipo_selecionado != 'all':
        filtered_df = filtered_df[filtered_df['Tipo'] == tipo_selecionado]
    if mes_selecionado != 'all':
        filtered_df = filtered_df[filtered_df['Mês-Ano'] == mes_selecionado]
    
    # [MUDANÇA] Calcular os 4 KPIs com base no filtered_df
    # Lidar com o caso de filtro vazio (evita divisão por zero)
    if filtered_df.empty:
        kpi_total_kg = 0
        kpi_total_doacoes = 0
        kpi_tipos_produtos = 0
        kpi_media_kg = 0
    else:
        kpi_total_kg = filtered_df['Quantidade Entregue'].sum()
        kpi_total_doacoes = len(filtered_df)
        kpi_tipos_produtos = filtered_df['Produto/Tipo'].nunique()
        kpi_media_kg = filtered_df['Quantidade Entregue'].mean()

    # [MUDANÇA] Criar o "children" (conteúdo) para cada card
    kpi1_children = [
        html.H3(formatar_kg(kpi_total_kg), className="card-value"),
        html.P("Total Entregue (Kg)", className="card-label")
    ]
    kpi2_children = [
        html.H3(formatar_num(kpi_total_doacoes), className="card-value"),
        html.P("Total de Doações", className="card-label")
    ]
    kpi3_children = [
        html.H3(formatar_num(kpi_tipos_produtos), className="card-value"),
        html.P("Tipos de Produtos", className="card-label")
    ]
    kpi4_children = [
        html.H3(formatar_kg(kpi_media_kg), className="card-value"),
        html.P("Média por Doação (Kg)", className="card-label")
    ]

    
    # === Gráfico 1: Linha (Evolução Temporal) ===
    line_data = filtered_df.groupby('Data da Doação')['Quantidade Entregue'].sum().reset_index()
    line_data['Data Formatada'] = line_data['Data da Doação'].dt.strftime('%d/%m/%Y')
    line_data['Qtd Formatada KG'] = line_data['Quantidade Entregue'].apply(formatar_kg)

    line_fig = px.line(
        line_data, 
        x='Data da Doação', 
        y='Quantidade Entregue',
        markers=True,
        custom_data=['Qtd Formatada KG', 'Data Formatada'] 
    )
    line_fig.update_layout(
        xaxis_title='Data', 
        yaxis_title='Total Entregue (Kg)',
        plot_bgcolor='rgba(0,0,0,0)', 
        paper_bgcolor='rgba(0,0,0,0)', 
        font=dict(color='#2c3e50'), 
        margin=dict(l=50, r=50, t=30, b=50), 
        height=400,
        xaxis_tickformat='%d/%m/%Y' 
    )
    line_fig.update_traces(
        hovertemplate="<b>Data:</b> %{customdata[1]}<br><b>Total:</b> %{customdata[0]}<extra></extra>",
        line=dict(width=3, color='#3498db'), 
        marker=dict(size=8, color='#2980b9')
    )
    
    # === Gráfico 2: Pizza (Distribuição por Tipo) ===
    pie_data = filtered_df.groupby('Tipo')['Quantidade Entregue'].sum().reset_index()
    pie_data = pie_data[pie_data['Quantidade Entregue'] > 0] 
    pie_data['Qtd Formatada KG'] = pie_data['Quantidade Entregue'].apply(formatar_kg)
    
    pie_fig = go.Figure()
    if not pie_data.empty:
        pie_fig.add_trace(go.Pie(
            labels=pie_data['Tipo'],
            values=pie_data['Quantidade Entregue'],
            customdata=pie_data['Qtd Formatada KG'],
            marker_colors=['#3498db', '#2ecc71', '#e74c3c', '#f39c12'],
            textposition='inside', 
            textinfo='percent+label',
            hovertemplate="<b>Tipo:</b> %{label}<br><b>Total:</b> %{customdata}<br><b>Porcentagem:</b> %{percent}<extra></extra>"
        ))
    else:
        # Se não houver dados (ex: filtro de mês sem doação daquele tipo), mostrar mensagem
        pie_fig.add_annotation(text="Sem dados para exibir", showarrow=False)
        
    pie_fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#2c3e50'), margin=dict(l=50, r=50, t=30, b=50), showlegend=True, height=400)
    
    # === Gráfico 3: Barras (Top 10 Produtos) ===
    bar_data = filtered_df.groupby('Produto/Tipo')['Quantidade Entregue'].sum().nlargest(10).reset_index()
    bar_data['Qtd Formatada KG'] = bar_data['Quantidade Entregue'].apply(formatar_kg)
    bar_data = bar_data.sort_values('Quantidade Entregue', ascending=True) 
    
    bar_fig = px.bar(
        bar_data, 
        x='Quantidade Entregue',
        y='Produto/Tipo', 
        orientation='h', 
        color='Quantidade Entregue',
        color_continuous_scale='Viridis',
        custom_data=['Qtd Formatada KG'] 
    )
    bar_fig.update_layout(xaxis_title='Total Entregue (Kg)', yaxis_title='Produto', plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#2c3e50'), margin=dict(l=50, r=50, t=30, b=50), height=400)
    bar_fig.update_traces(
        hovertemplate="<b>Produto:</b> %{y}<br><b>Total:</b> %{customdata[0]}<extra></extra>"
    )
    
    # === Gráfico 4: Mensal (Comparativo Mensal) ===
    # [MUDANÇA] Usar o df_agrupado_mes (geral) se o filtro de mês for 'all'
    # mas filtrado pelo tipo selecionado
    if tipo_selecionado != 'all':
        monthly_df_filtered = df[df['Tipo'] == tipo_selecionado]
    else:
        monthly_df_filtered = df.copy()
    
    monthly_data = monthly_df_filtered.groupby('Mês-Ano')['Quantidade Entregue'].sum().reset_index()
    monthly_data['Qtd Formatada KG'] = monthly_data['Quantidade Entregue'].apply(formatar_kg)
    monthly_data['Mês-Ano-DT'] = pd.to_datetime(monthly_data['Mês-Ano'] + '/01', format='%m/%Y/%d')
    monthly_data = monthly_data.sort_values('Mês-Ano-DT')
    
    monthly_fig = px.bar(
        monthly_data, 
        x='Mês-Ano', 
        y='Quantidade Entregue',
        color='Quantidade Entregue',
        color_continuous_scale='Blues',
        custom_data=['Qtd Formatada KG'] 
    )
    # [MUDANÇA] Se um mês específico for selecionado, destacar essa barra
    if mes_selecionado != 'all':
        cores = ['#3498db'] * len(monthly_data) # Cor padrão
        if mes_selecionado in monthly_data['Mês-Ano'].values:
            idx = monthly_data[monthly_data['Mês-Ano'] == mes_selecionado].index[0]
            cores[idx] = '#e74c3c' # Cor de destaque
        monthly_fig.update_traces(marker_color=cores)

    monthly_fig.update_layout(xaxis_title='Mês', yaxis_title='Total Entregue (Kg)', plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='#2c3e50'), margin=dict(l=50, r=50, t=30, b=50), height=400)
    monthly_fig.update_traces(
        hovertemplate="<b>Mês:</b> %{x}<br><b>Total:</b> %{customdata[0]}<extra></extra>"
    )
    
    # === Gráfico 5: Projeção (Quantidade "Acumulada") ===
    
    # [MUDANÇA] A projeção deve se basear no filtro de TIPO, mas ignorar o filtro de MÊS
    if tipo_selecionado != 'all':
        proj_df_filtered = df[df['Tipo'] == tipo_selecionado]
    else:
        proj_df_filtered = df.copy()

    proj_agrupado_mes = proj_df_filtered.groupby('Mês-Ano')['Quantidade Entregue'].sum().reset_index()
    proj_agrupado_mes['Mês-Ano-DT'] = pd.to_datetime(proj_agrupado_mes['Mês-Ano'] + '/01', format='%m/%Y/%d')
    proj_agrupado_mes = proj_agrupado_mes.sort_values('Mês-Ano-DT')
    proj_agrupado_mes['Qtd Acumulada'] = proj_agrupado_mes['Quantidade Entregue'].cumsum()
    df_projecao_atual = proj_agrupado_mes.copy()


    if len(df_projecao_atual) > 1:
        crescimento_medio_absoluto = df_projecao_atual['Quantidade Entregue'].mean()
    elif not df_projecao_atual.empty:
        crescimento_medio_absoluto = df_projecao_atual['Quantidade Entregue'].iloc[0]
    else:
        crescimento_medio_absoluto = 0 # Padrão
        
    meses_projecao = 6 
    meses_labels = list(df_projecao_atual['Mês-Ano']) + [f"Futuro {i+1}" for i in range(meses_projecao)]
    
    if not df_projecao_atual.empty:
        valores_acumulados_projetados = list(df_projecao_atual['Qtd Acumulada'])
        ultimo_valor_acumulado = valores_acumulados_projetados[-1]
    else:
        valores_acumulados_projetados = [0]
        ultimo_valor_acumulado = 0

    
    for i in range(meses_projecao):
        crescimento = crescimento_medio_absoluto * (0.9 + 0.2 * np.random.random()) 
        ultimo_valor_acumulado += crescimento
        valores_acumulados_projetados.append(ultimo_valor_acumulado)
        
    proj_fig = go.Figure()
    
    hover_template_vm = "<b>Período:</b> %{x}<br><b>Total (Kg):</b> %{customdata}<extra></extra>"
    valores_formatados_hover = [formatar_kg(v) for v in valores_acumulados_projetados]

    # Histórico
    # [MUDANÇA] Corrigir bug de indexação se o histórico estiver vazio
    hist_len = len(df_projecao_atual)
    if hist_len > 0:
        proj_fig.add_trace(go.Scatter(
            x=meses_labels[:hist_len], 
            y=valores_acumulados_projetados[:hist_len], 
            mode='lines+markers', name='Histórico', 
            line=dict(color='#3498db', width=4), 
            marker=dict(size=8, color='#3498db'),
            customdata=valores_formatados_hover[:hist_len], 
            hovertemplate=hover_template_vm 
        ))
    
    # Projeção
    # [MUDANÇA] Garantir que a projeção comece do ponto certo
    start_index = max(0, hist_len - 1)
    proj_fig.add_trace(go.Scatter(
        x=meses_labels[start_index:], 
        y=valores_acumulados_projetados[start_index:], 
        mode='lines+markers', name='Projeção', 
        line=dict(color='#e74c3c', width=4, dash='dash'), 
        marker=dict(size=6, color='#e74c3c'),
        customdata=valores_formatados_hover[start_index:], 
        hovertemplate=hover_template_vm 
    ))
    
    # Evitar erro se o histórico estiver vazio
    if hist_len > 0:
        crescimento_total = valores_acumulados_projetados[-1] - valores_acumulados_projetados[0]
        if valores_acumulados_projetados[0] != 0:
            crescimento_percentual = (crescimento_total / valores_acumulados_projetados[0]) * 100
        else:
            crescimento_percentual = float('inf')
        ultimo_valor_label = formatar_kg(valores_acumulados_projetados[-1])
        titulo_proj = f"Projeção: {ultimo_valor_label} entregues em {meses_projecao} meses<br><sub>Crescimento de {crescimento_percentual:.1f}% no período</sub>"
    else:
        titulo_proj = "Sem dados históricos para projetar"


    proj_fig.update_layout(
        title=titulo_proj, 
        xaxis_title="Período", 
        yaxis_title="Total Entregue (Kg)",
        plot_bgcolor='rgba(0,0,0,0)', 
        paper_bgcolor='rgba(0,0,0,0)', 
        font=dict(color='#2c3e50'), 
        margin=dict(l=50, r=50, t=100, b=50), 
        height=500, 
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1), 
        xaxis=dict(tickangle=45, tickmode='array', tickvals=meses_labels[::max(1, len(meses_labels)//8)])
    )
    
    # [MUDANÇA] Retornar todos os 9 outputs
    return kpi1_children, kpi2_children, kpi3_children, kpi4_children, line_fig, pie_fig, bar_fig, monthly_fig, proj_fig 

# Executar o app
if __name__ == '__main__':
    app.run(debug=True, port=8050)