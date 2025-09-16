import os
import pandas as pd
import streamlit as st
import plotly.express as px
from datetime import datetime

st.subheader("📑 Upload dos arquivos")
data_sheet = st.text_input("A pasta de trabalho que será carregada é:", value="Base Taxa Real")

input_file = st.file_uploader("Faça upload da planilha", type=["csv", "xls", "xlsx"])

if input_file is not None:
    try:
        if input_file.name.endswith('.csv'):
            df = pd.read_csv(input_file)
            st.success("Arquivo CSV carregado com sucesso!")

        elif input_file.name.endswith(('.xls', '.xlsx')):
            # Lê a aba específica
            xls = pd.ExcelFile(input_file)
            if data_sheet in xls.sheet_names:
                df = pd.read_excel(xls, sheet_name=data_sheet)
                st.success(f"Pasta de trabalho '{data_sheet}' carregada com sucesso!")
            else:
                st.error(f"Pasta de trabalho '{data_sheet}' não encontrada. Abas disponíveis: {', '.join(xls.sheet_names)}")
                df = None
        else:
            st.error("Formato de arquivo não suportado.")
            df = None

        # Exibe o dataframe, se carregado
        if df is not None:

            
            # Conversão de colunas de data/hora
            df['Data prevista de entrega'] = pd.to_datetime(df['Data prevista de entrega'], errors='coerce')       

            # -----------------------
            # 🎯 SIDEBAR DE FILTROS
            # -----------------------
            st.sidebar.header("📌 Filtros")

            # Data prevista de entrega
            data_min = df['Data prevista de entrega'].min()
            data_max = df['Data prevista de entrega'].max()
            data_inicio, data_fim = st.sidebar.date_input(
                "Data prevista de entrega:",
                value=(data_min, data_max),
                min_value=data_min,
                max_value=data_max
            )

            # Digitalizador
            digitalizadores = df['Digitalizador de Saída para Entrega'].dropna().unique().tolist()
            digitalizador_selecionado = st.sidebar.multiselect(
                "Digitalizador de Saída para Entrega:",
                options=digitalizadores,
                default=[]
            )

            # Entregador
            entregadores = df['Entregador'].dropna().unique().tolist()
            entregador_selecionado = st.sidebar.multiselect(
                "Entregador:",
                options=entregadores,
                default=[]
            )

            # Tipo problemático
            tipos_problema = df['Tipo problemático'].dropna().unique().tolist()
            tipo_problema_selecionado = st.sidebar.multiselect(
                "Tipo problemático:",
                options=tipos_problema,
                default=[]
            )

            # Entregue no prazo？
            status_prazo = df['Entregue no prazo？'].dropna().unique().tolist()
            status_selecionado = st.sidebar.multiselect(
                "Entregue no prazo?",
                options=status_prazo,
                default=[]
            )

            # --------------------------
            # ✅ APLICANDO OS FILTROS
            # --------------------------
            # df_filtrado = df[
            #     (df['Data prevista de entrega'] >= pd.to_datetime(data_inicio)) &
            #     (df['Data prevista de entrega'] <= pd.to_datetime(data_fim)) &
            #     (df['Digitalizador de Saída para Entrega'].isin(digitalizador_selecionado)) &
            #     (df['Entregador'].isin(entregador_selecionado)) &
            #     (df['Tipo problemático'].isin(tipo_problema_selecionado)) &
            #     (df['Entregue no prazo？'].isin(status_selecionado))
            # ]
            df_filtrado = df.copy()
            # Aplica os filtros somente se forem diferentes dos valores padrões
            if data_inicio != data_min or data_fim != data_max:
                df_filtrado = df_filtrado[
                    (df_filtrado['Data prevista de entrega'] >= pd.to_datetime(data_inicio)) &
                    (df_filtrado['Data prevista de entrega'] <= pd.to_datetime(data_fim))
                ]

            if digitalizador_selecionado and digitalizador_selecionado != digitalizadores:
                df_filtrado = df_filtrado[df_filtrado['Digitalizador de Saída para Entrega'].isin(digitalizador_selecionado)]

            if entregador_selecionado and entregador_selecionado != entregadores:
                df_filtrado = df_filtrado[df_filtrado['Entregador'].isin(entregador_selecionado)]

            if tipo_problema_selecionado and tipo_problema_selecionado != tipos_problema:
                df_filtrado = df_filtrado[df_filtrado['Tipo problemático'].isin(tipo_problema_selecionado)]

            if status_selecionado and status_selecionado != status_prazo:
                df_filtrado = df_filtrado[df_filtrado['Entregue no prazo？'].isin(status_selecionado)]

            # -------------------------
            # 📊 EXIBIÇÃO DOS DADOS
            # -------------------------
            st.subheader("📋 Amostra dos dados filtrados")
            st.dataframe(df_filtrado)

            st.markdown("---")

            # -------------------------
            # 📈 GRÁFICOS
            # -------------------------
            st.subheader("📈 Visualizações dos Dados")

            # Gráfico 1: Entregas por Entregador
            entregador_count = df_filtrado['Entregador'].value_counts().reset_index()
            entregador_count.columns = ['Entregador', 'Quantidade de Entregas']
            fig1 = px.bar(entregador_count, x='Entregador', y='Quantidade de Entregas',
                            title="Entregas por Entregador", text_auto=True)
            st.plotly_chart(fig1, use_container_width=True)

            # Gráfico 2: Entregas ao longo do tempo
            entregas_por_dia = df_filtrado['Data prevista de entrega'].value_counts().sort_index().reset_index()
            entregas_por_dia.columns = ['Data', 'Quantidade de Entregas']
            fig2 = px.line(entregas_por_dia, x='Data', y='Quantidade de Entregas',
                            title="Entregas por Data Prevista")
            st.plotly_chart(fig2, use_container_width=True)

            # Gráfico 3: Tipos de Problemas
            problemas = df_filtrado['Tipo problemático'].value_counts().reset_index()
            problemas.columns = ['Tipo de Problema', 'Ocorrências']
            fig3 = px.bar(problemas, x='Tipo de Problema', y='Ocorrências',
                          title="Ocorrência por Tipo de Problema", text_auto=True)
            st.plotly_chart(fig3, use_container_width=True)

            # Gráfico 4: Taxa de Entregas no Prazo
            prazo = df_filtrado['Entregue no prazo？'].value_counts().reset_index()
            prazo.columns = ['Status', 'Quantidade']
            fig4 = px.pie(prazo, names='Status', values='Quantidade', title="Taxa de Entregas no Prazo")
            st.plotly_chart(fig4, use_container_width=True)

    except Exception as e:
        st.error(f"Ocorreu um erro ao ler o arquivo: {str(e)}")












# caminho_para_dados = "https://raw.githubusercontent.com/plotly/datasets/master/gapminder_unfiltered.csv"

# @st.cache_data
# def carregar_dados():
#     df = pd.read_csv(caminho_para_dados)
#     json_data = df.to_json(orient="records", indent=2)

#     with open("data.json", "w", encoding="utf-8") as f:
#         f.write(json_data)

#     return df


# df = carregar_dados()

# #Titulo
# st.title("🌍 Dashboard - Gapminder")

# Sidebar - filtros
#st.sidebar.header("Filtros")

# Filtrar por continente
# continentes = df['continent'].dropna().unique().tolist()
# continente_selecionado = st.sidebar.multiselect(
#     "Selecione os continentes:",
#     options=continentes,
#     default=continentes
# )

# # Filtrar por ano
# anos = sorted(df['year'].dropna().unique())
# ano_selecionado = st.sidebar.selectbox("Selecione o ano:", options=anos)

# # Filtrar por país
# paises_disponiveis = df[df['continent'].isin(continente_selecionado)]['country'].unique()
# paises_selecionados = st.sidebar.multiselect(
#     "Selecione os países (opcional):",
#     options=sorted(paises_disponiveis),
#     default=[]
# )

# # Aplicar filtros
# df_filtrado = df[
#     (df['continent'].isin(continente_selecionado)) &
#     (df['year'] == ano_selecionado)
# ]


# if paises_selecionados:
#     df_filtrado = df_filtrado[df_filtrado['country'].isin(paises_selecionados)]

# # Gráfico de dispersão
# st.subheader("💹 PIB per capita vs Expectativa de Vida")
# fig_disp = px.scatter(
#     df_filtrado,
#     x="gdpPercap",
#     y="lifeExp",
#     size="pop",
#     color="continent",
#     hover_name="country",
#     log_x=True,
#     size_max=60,
#     labels={"gdpPercap": "PIB per capita", "lifeExp": "Expectativa de vida"},
#     title=f"Dados de {ano_selecionado}"
# )
# st.plotly_chart(fig_disp)

# # Gráfico de linha (evolução ao longo do tempo)
# if paises_selecionados:
#     st.subheader("📈 Evolução da Expectativa de Vida")
#     df_linha = df[df['country'].isin(paises_selecionados)]
#     fig_linha = px.line(
#         df_linha,
#         x="year",
#         y="lifeExp",
#         color="country",
#         markers=True,
#         labels={"lifeExp": "Expectativa de vida", "year": "Ano"},
#     )
#     st.plotly_chart(fig_linha)

# # Tabela
# st.subheader("🗂️ Dados filtrados")
# st.dataframe(df_filtrado)

# Rodapé
st.markdown("---")
st.markdown("Desenvolvido com ❤️ - Hyperware Tecnologia")




# caminho_para_planilhas = r"C:\Users\rodrigo.garcez\Desktop\Nova_pasta\Análise de Dados\análise_excel\sheets"
# arquivos = os.listdir(caminho_para_planilhas)

# planilhas = [sheet for sheet in arquivos if sheet.endswith('xlsx') or sheet.endswith('xls') or sheet.endswith('csv')]

# dataframes = []

# for nome_arquivo in planilhas:
#     caminho_completo = os.path.join(caminho_para_planilhas, nome_arquivo)
    
#     try:
#         if nome_arquivo.endswith('csv'):
#             df = pd.read_csv(caminho_completo)
#         else:
#             df = pd.read_excel(caminho_completo)

#         dataframes.append(df)
#     except Exception as e:
#         st.warning(f"Erro ao carregar {nome_arquivo}: {e}")

# # Concatena todos os DataFrames
# if dataframes:
#     df_geral = pd.concat(dataframes, ignore_index=True)
# else:
#     st.error("Nenhuma planilha foi carregada.")

# #Filtrar Fase
# filtro_por_fase = st.selectbox("Selecione uma fase: ", sorted(df_geral['FASE'].dropna().astype(str).unique()))
# df_fase = df[df['FASE'] == filtro_por_fase]
# total_fase = df_fase['VALOR LIQUIDO'].sum()
# valor_formatado = f"{total_fase:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")
# st.subheader(f"Total para fase {filtro_por_fase}: R$ {valor_formatado}")

# #Filtrar agrupador dentro da fase
# agrupadores_disponiveis = sorted(df_fase['AGRUPADOR'].unique())
# agrupador_selecionado = st.selectbox("Selecione um Agrupador", agrupadores_disponiveis)
# df_agrupador_por_fase = df_fase[df_fase['AGRUPADOR'] == agrupador_selecionado]
# total_agrupador_fase = df_agrupador_por_fase['VALOR LIQUIDO'].sum()
# valor_formatado_agrupador_por_fase = f"{total_agrupador_fase:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")

# # Total do agrupador global
# df_agrupador_global = df[df['AGRUPADOR'] == agrupador_selecionado]
# total_agrupador_global = df_agrupador_global['VALOR LIQUIDO'].sum()
# valor_formatado_agrupador_global = f"{total_agrupador_global:,.2f}".replace(",", "v").replace(".", ",").replace("v", ".")

# st.subheader(f"Total global do agrupador {agrupador_selecionado}: R$ {valor_formatado_agrupador_global}")
# st.subheader(f"Total do agrupador {agrupador_selecionado} na fase {filtro_por_fase}: R$ {valor_formatado_agrupador_por_fase}")



# coluna_grafico_tipo_transacao = 'TIPO DE TRANSAÇÃO'

# if 'TIPO DE TRANSAÇÃO' in df_geral.columns:
#     contagem_transacoes = df_geral['TIPO DE TRANSAÇÃO'].dropna().value_counts().reset_index()
#     contagem_transacoes.columns = ['TIPO DE TRANSAÇÃO', 'QUANTIDADE']

#     fig = px.bar(contagem_transacoes, x='TIPO DE TRANSAÇÃO', y='QUANTIDADE',
#                  title='Ocorrências por Tipo de Transação',
#                  text='QUANTIDADE')
#     fig.update_layout(xaxis_tickangle=-45, height=500)
#     st.plotly_chart(fig, use_container_width=True)
# else:
#     st.warning("Coluna 'TIPO DE TRANSAÇÃO' não encontrada no DataFrame.")

