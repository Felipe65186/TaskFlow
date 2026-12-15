import json
from datetime import date, timedelta
from math import ceil
from pathlib import Path

import streamlit as st
import TaskFlow as gerenciador


ARQUIVO_CONFIGURACOES = Path(__file__).with_name("configuracoes.json")
CONFIGURACOES_PADRAO = {
    "tema": "Claro",
    "prioridade_padrao": "média",
    "mostrar_concluidas": True,
    "formato_data": "DD/MM/AAAA"
}
FORMATOS_DATA = {
    "DD/MM/AAAA": {
        "streamlit": "DD/MM/YYYY",
        "python": "%d/%m/%Y",
        "vega": "%d/%m/%Y"
    },
    "AAAA-MM-DD": {
        "streamlit": "YYYY-MM-DD",
        "python": "%Y-%m-%d",
        "vega": "%Y-%m-%d"
    }
}


def validar_configuracoes(dados):
    if not isinstance(dados, dict):
        raise ValueError("As configurações devem estar em um objeto JSON.")

    resultado = CONFIGURACOES_PADRAO.copy()
    resultado.update(
        {
            chave: dados[chave]
            for chave in CONFIGURACOES_PADRAO
            if chave in dados
        }
    )

    if resultado["tema"] not in ("Claro", "Escuro"):
        raise ValueError("O tema precisa ser Claro ou Escuro.")
    if resultado["prioridade_padrao"] not in ("baixa", "média", "alta"):
        raise ValueError("A prioridade padrão não é válida.")
    if not isinstance(resultado["mostrar_concluidas"], bool):
        raise ValueError(
            "A opção de tarefas concluídas precisa ser verdadeira ou falsa."
        )
    if (
        not isinstance(resultado["formato_data"], str)
        or resultado["formato_data"] not in FORMATOS_DATA
    ):
        raise ValueError("O formato de data não é válido.")

    return resultado


def carregar_configuracoes():
    if not ARQUIVO_CONFIGURACOES.exists():
        return CONFIGURACOES_PADRAO.copy()

    with ARQUIVO_CONFIGURACOES.open("r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    return validar_configuracoes(dados)


def salvar_configuracoes(dados):
    configuracoes_validas = validar_configuracoes(dados)
    with ARQUIVO_CONFIGURACOES.open("w", encoding="utf-8") as arquivo:
        json.dump(configuracoes_validas, arquivo, ensure_ascii=False, indent=4)

    return configuracoes_validas


def formatar_data(data_iso):
    if not data_iso:
        return ""

    data = date.fromisoformat(data_iso)
    formato = FORMATOS_DATA[configuracoes["formato_data"]]["python"]
    return data.strftime(formato)


configuracoes = carregar_configuracoes()

icones_categorias = {
    "estudo": "📚",
    "estudos": "📚",
    "faculdade": "🎓",
    "trabalho": "💼",
    "pessoal": "🏠",
    "casa": "🏠",
    "saúde": "🩺",
    "saude": "🩺",
    "finanças": "💰",
    "financas": "💰",
    "lazer": "🎮",
    "projetos": "🗂️"
}


def obter_icone_categoria(categoria):
    chave_categoria = (categoria or "").strip().casefold()
    return icones_categorias.get(chave_categoria, "📌")


opcoes_categorias = {
    "📚 Estudos": "estudos",
    "🎓 Faculdade": "faculdade",
    "💼 Trabalho": "trabalho",
    "🏠 Pessoal": "pessoal",
    "🩺 Saúde": "saúde",
    "💰 Finanças": "finanças",
    "🎮 Lazer": "lazer",
    "🗂️ Projetos": "projetos"
}


st.set_page_config(
    page_title="Task Flow",
    layout="wide"
)

st.sidebar.markdown(
    "<h1 style='color: #7c5cff;'>Task Flow</h1>",
    unsafe_allow_html=True
)

opcoes_menu = [
    ("visao_geral", "🏠 Visão geral"),
    ("tarefas", "✅ Tarefas"),
    ("graficos", "📊 Gráficos"),
    ("configuracoes", "⚙️ Configurações")
]

if "secao_atual" not in st.session_state:
    st.session_state["secao_atual"] = "visao_geral"

for identificador, nome_opcao in opcoes_menu:
    if st.sidebar.button(
        nome_opcao,
        key=f"navegacao_{identificador}",
        use_container_width=True
    ):
        st.session_state["secao_atual"] = identificador
        st.rerun()

secao_atual = st.session_state["secao_atual"]
if secao_atual in ("categorias", "calendario"):
    secao_atual = "visao_geral"
    st.session_state["secao_atual"] = secao_atual

tema_escuro = configuracoes["tema"] == "Escuro"
cor_fundo_grafico = "#161b22" if tema_escuro else "#ffffff"
cor_texto_grafico = "#e6edf3" if tema_escuro else "#222222"
cor_grade_grafico = "#30363d" if tema_escuro else "#d9d9d9"
cor_borda_grafico = "#30363d" if tema_escuro else "#dddddd"

if tema_escuro:
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #0e1117;
            color: #e6edf3;
        }

        .stApp h1,
        .stApp h2,
        .stApp h3,
        .stApp [data-testid="stSubheader"] {
            color: #e6edf3;
        }

        [data-testid="stSidebar"] {
            background-color: #161b22;
        }

        [data-testid="stMarkdownContainer"] p,
        [data-testid="stWidgetLabel"] p,
        [data-testid="stCaptionContainer"],
        [data-testid="stCheckbox"] label,
        [data-testid="stRadio"] label {
            color: #e6edf3;
        }

        .stApp input,
        .stApp textarea,
        .stApp [data-baseweb="select"] > div {
            background-color: #21262d !important;
            color: #f0f6fc !important;
            border-color: #30363d !important;
        }

        .stApp button {
            background-color: #21262d !important;
            color: #f0f6fc !important;
            border-color: #30363d !important;
        }

        [data-testid="stFileUploader"] section {
            background-color: #21262d;
            color: #f0f6fc;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

st.markdown(
    f"""
    <style>
    [data-testid="stSidebar"] div[data-testid="stButton"] > button {{
        width: calc(100% + 2rem);
        margin-left: -1rem;
        box-sizing: border-box;
        min-height: 2rem;
        padding: 0.35rem 1rem;
        text-align: left;
        justify-content: flex-start;
        background: transparent !important;
        border: none !important;
        border-radius: 0.25rem !important;
        box-shadow: none !important;
    }}

    [data-testid="stSidebar"] div[data-testid="stButton"] > button:hover {{
        background: rgba(124, 92, 255, 0.12) !important;
        border: none !important;
    }}

    [data-testid="stSidebar"] div[class*="st-key-navegacao_{secao_atual}"] button {{
        color: #7c5cff !important;
        font-weight: 600;
        border-left: 3px solid #7c5cff !important;
    }}

    div[class*="st-key-indicador_"] button {{
        min-height: 5.5rem;
        white-space: pre-line;
        font-weight: 700;
        text-align: center;
    }}

    div[class*="st-key-indicador_pendentes"] button {{
        background-color: #2979ff !important;
        color: white !important;
        border-color: #2979ff !important;
    }}

    div[class*="st-key-indicador_concluidas"] button {{
        background-color: #00c853 !important;
        color: white !important;
        border-color: #00c853 !important;
    }}

    div[class*="st-key-indicador_atrasadas"] button {{
        background-color: #ff1744 !important;
        color: white !important;
        border-color: #ff1744 !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

if secao_atual == "configuracoes":
    st.title("Configurações")
    st.subheader("Aparência e preferências")

    with st.form("form_configuracoes"):
        tema = st.selectbox(
            "Tema",
            ["Claro", "Escuro"],
            index=["Claro", "Escuro"].index(configuracoes["tema"])
        )
        prioridade_padrao = st.selectbox(
            "Prioridade padrão para novas tarefas",
            ["baixa", "média", "alta"],
            index=["baixa", "média", "alta"].index(
                configuracoes["prioridade_padrao"]
            ),
            format_func=lambda prioridade: {
                "baixa": "Baixa",
                "média": "Média",
                "alta": "Alta"
            }[prioridade]
        )
        mostrar_concluidas = st.checkbox(
            "Mostrar tarefas concluídas quando o filtro estiver em Todas",
            value=configuracoes["mostrar_concluidas"]
        )
        formato_data = st.selectbox(
            "Formato de exibição das datas",
            list(FORMATOS_DATA),
            index=list(FORMATOS_DATA).index(configuracoes["formato_data"])
        )

        salvar_preferencias = st.form_submit_button("Salvar configurações")

    st.caption(
        "O filtro de status Concluída continuará mostrando as tarefas "
        "concluídas, mesmo quando elas estiverem ocultas na lista geral."
    )

    if salvar_preferencias:
        novas_configuracoes = {
            "tema": tema,
            "prioridade_padrao": prioridade_padrao,
            "mostrar_concluidas": mostrar_concluidas,
            "formato_data": formato_data
        }
        try:
            salvar_configuracoes(novas_configuracoes)
        except ValueError as erro:
            st.error(str(erro))
        except OSError as erro:
            st.error(f"Não foi possível salvar as configurações: {erro}")
        else:
            st.session_state["configuracoes_salvas"] = True
            st.rerun()

    if st.session_state.pop("configuracoes_salvas", False):
        st.success("Configurações salvas!")

    st.divider()
    st.subheader("Segurança e dados")

    if st.session_state.pop("tarefas_excluidas_todas", False):
        st.success("Todas as tarefas foram excluídas.")
    if st.session_state.pop("tarefas_restauradas", False):
        st.success("Os dados foram restaurados.")

    if st.button("Excluir todas as tarefas", key="solicitar_exclusao_total"):
        st.session_state["confirmar_exclusao_total_pendente"] = True
        st.rerun()

    if st.session_state.get("confirmar_exclusao_total_pendente", False):
        st.warning(
            "Esta ação excluirá todas as tarefas e não poderá ser desfeita."
        )
        confirmar_exclusao, cancelar_exclusao_total = st.columns(2)
        if confirmar_exclusao.button(
            "Confirmar exclusão",
            key="botao_confirmar_exclusao_total"
        ):
            try:
                gerenciador.excluir_todas_tarefas()
            except OSError as erro:
                st.error(f"Não foi possível excluir as tarefas: {erro}")
            else:
                st.session_state["confirmar_exclusao_total_pendente"] = False
                st.session_state["tarefas_excluidas_todas"] = True
                st.rerun()

        if cancelar_exclusao_total.button(
            "Cancelar",
            key="cancelar_exclusao_total"
        ):
            st.session_state["confirmar_exclusao_total_pendente"] = False
            st.rerun()

    st.markdown("**Restaurar tarefas de um arquivo JSON**")
    arquivo_backup = st.file_uploader(
        "Selecione um backup JSON",
        type=["json"],
        key="arquivo_backup_restauracao"
    )

    if st.button(
        "Preparar restauração",
        key="preparar_restauracao",
        disabled=arquivo_backup is None
    ):
        st.session_state["dados_restauracao_pendentes"] = (
            arquivo_backup.getvalue()
        )
        st.session_state["nome_backup_pendente"] = arquivo_backup.name
        st.session_state["confirmar_restauracao_pendente"] = True
        st.rerun()

    if st.session_state.get("confirmar_restauracao_pendente", False):
        st.warning(
            "O backup "
            f"'{st.session_state['nome_backup_pendente']}' substituirá "
            "todas as tarefas atuais."
        )
        confirmar_restauracao, cancelar_restauracao = st.columns(2)

        if confirmar_restauracao.button(
            "Confirmar restauração",
            key="botao_confirmar_restauracao"
        ):
            try:
                dados_backup = json.loads(
                    st.session_state["dados_restauracao_pendentes"].decode(
                        "utf-8-sig"
                    )
                )
            except UnicodeDecodeError:
                st.error("O arquivo precisa estar codificado em UTF-8.")
            except json.JSONDecodeError as erro:
                st.error(f"O arquivo não contém um JSON válido: {erro.msg}.")
            else:
                try:
                    gerenciador.restaurar_tarefas(dados_backup)
                except ValueError as erro:
                    st.error(f"O backup contém tarefas inválidas: {erro}")
                except OSError as erro:
                    st.error(f"Não foi possível salvar o backup restaurado: {erro}")
                else:
                    st.session_state["confirmar_restauracao_pendente"] = False
                    st.session_state.pop("dados_restauracao_pendentes", None)
                    st.session_state.pop("nome_backup_pendente", None)
                    st.session_state["tarefas_restauradas"] = True
                    st.rerun()

        if cancelar_restauracao.button(
            "Cancelar",
            key="cancelar_restauracao"
        ):
            st.session_state["confirmar_restauracao_pendente"] = False
            st.session_state.pop("dados_restauracao_pendentes", None)
            st.session_state.pop("nome_backup_pendente", None)
            st.rerun()

    st.stop()

if secao_atual == "graficos":
    st.title("Gráficos")
    st.subheader("Quantidade de tarefas por categoria")

    tarefas_grafico = gerenciador.filtrar_tarefas()
    contagem_categorias = {}
    nomes_categorias = {
        valor.casefold(): rotulo
        for rotulo, valor in opcoes_categorias.items()
    }

    for tarefa in tarefas_grafico:
        categoria = (tarefa["categoria"] or "").strip()
        chave_categoria = categoria.casefold() or "sem categoria"
        nome_categoria = (
            nomes_categorias.get(chave_categoria)
            or categoria
            or "Sem categoria"
        )

        if chave_categoria not in contagem_categorias:
            contagem_categorias[chave_categoria] = {
                "categoria": nome_categoria,
                "quantidade": 0
            }

        contagem_categorias[chave_categoria]["quantidade"] += 1

    if not tarefas_grafico:
        st.info("Cadastre tarefas para visualizar o gráfico por categoria.")
    else:
        dados_grafico = [
            {
                "categoria": dados["categoria"],
                "quantidade": dados["quantidade"]
            }
            for dados in contagem_categorias.values()
        ]

        st.vega_lite_chart(
            spec={
                "data": {"values": dados_grafico},
                "layer": [
                    {
                        "mark": {
                            "type": "arc",
                            "outerRadius": 150,
                            "stroke": "white",
                            "strokeWidth": 2
                        },
                        "encoding": {
                            "theta": {
                                "field": "quantidade",
                                "type": "quantitative"
                            },
                            "color": {
                                "field": "categoria",
                                "type": "nominal",
                                "title": "Categoria",
                                "scale": {"scheme": "category10"}
                            },
                            "tooltip": [
                                {
                                    "field": "categoria",
                                    "type": "nominal",
                                    "title": "Categoria"
                                },
                                {
                                    "field": "quantidade",
                                    "type": "quantitative",
                                    "title": "Tarefas"
                                }
                            ]
                        }
                    }
                ],
                "view": {"stroke": None},
                "config": {
                    "background": cor_fundo_grafico,
                    "legend": {
                        "orient": "right",
                        "labelColor": cor_texto_grafico,
                        "titleColor": cor_texto_grafico
                    }
                }
            },
            width="stretch",
            theme=None
        )

    st.divider()
    st.caption(
        "O gráfico mostra quantas tarefas foram concluídas em cada dia."
    )

    conclusoes_por_data = {}
    for tarefa in tarefas_grafico:
        data_conclusao = tarefa.get("data_conclusao")
        if tarefa["concluida"] and data_conclusao:
            data = date.fromisoformat(data_conclusao)
            conclusoes_por_data[data] = (
                conclusoes_por_data.get(data, 0) + 1
            )

    if not conclusoes_por_data:
        st.info(
            "Ainda não há tarefas concluídas com data registrada para "
            "exibir a produtividade."
        )
    else:
        dados_produtividade = []
        for data, quantidade in sorted(conclusoes_por_data.items()):
            dados_produtividade.append(
                {
                    "data": data.isoformat(),
                    "concluidas": quantidade
                }
            )

        datas_produtividade = [
            date.fromisoformat(item["data"])
            for item in dados_produtividade
        ]
        intervalo_dias = (
            max(datas_produtividade) - min(datas_produtividade)
        ).days
        margem_dias = max(1, ceil(intervalo_dias * 0.02))
        limite_x_inicial = (
            min(datas_produtividade) - timedelta(days=margem_dias)
        ).isoformat()
        limite_x_final = (
            max(datas_produtividade) + timedelta(days=margem_dias)
        ).isoformat()

        st.vega_lite_chart(
            spec={
                "data": {"values": dados_produtividade},
                "title": {
                    "text": "Produtividade ao longo do tempo",
                    "anchor": "start",
                    "font": "serif",
                    "fontSize": 18,
                    "color": cor_texto_grafico
                },
                "layer": [
                    {
                        "mark": {
                            "type": "bar",
                            "color": "#e7514a",
                            "size": 18
                        },
                        "encoding": {
                            "tooltip": [
                                {
                                    "field": "data",
                                    "type": "temporal",
                                    "title": "Data",
                                    "format": FORMATOS_DATA[
                                        configuracoes["formato_data"]
                                    ]["vega"]
                                },
                                {
                                    "field": "concluidas",
                                    "type": "quantitative",
                                    "title": "Concluídas neste dia"
                                }
                            ]
                        }
                    },
                    {
                        "mark": {
                            "type": "point",
                            "filled": True,
                            "size": 90,
                            "fill": cor_fundo_grafico,
                            "stroke": "#e7514a",
                            "strokeWidth": 2
                        }
                    },
                    {
                        "mark": {
                            "type": "text",
                            "dy": -10,
                            "fontSize": 16,
                            "fontWeight": "bold",
                            "color": cor_texto_grafico
                        },
                        "encoding": {
                            "text": {
                                "field": "concluidas",
                                "type": "quantitative"
                            }
                        }
                    }
                ],
                "encoding": {
                    "x": {
                        "field": "data",
                        "type": "temporal",
                        "title": "Data da conclusão",
                        "scale": {
                            "type": "utc",
                            "domain": [
                                limite_x_inicial,
                                limite_x_final
                            ]
                        },
                        "axis": {
                            "format": FORMATOS_DATA[
                                configuracoes["formato_data"]
                            ]["vega"],
                            "tickCount": {
                                "interval": "day",
                                "step": 1
                            }
                        }
                    },
                    "y": {
                        "field": "concluidas",
                        "type": "quantitative",
                        "title": "Tarefas concluídas no dia",
                        "scale": {
                            "domain": [
                                0,
                                max(conclusoes_por_data.values()) + 1
                            ],
                            "nice": False
                        },
                        "axis": {
                            "format": "d",
                            "tickMinStep": 1,
                            "labelFontSize": 15,
                            "labelFontWeight": "bold",
                            "titleFontSize": 16,
                            "titleFontWeight": "bold"
                        }
                    }
                },
                "view": {"stroke": cor_borda_grafico},
                "config": {
                    "background": cor_fundo_grafico,
                    "axis": {
                        "labelColor": cor_texto_grafico,
                        "titleColor": cor_texto_grafico,
                        "gridColor": cor_grade_grafico,
                        "domainColor": cor_borda_grafico,
                        "tickColor": cor_borda_grafico
                    }
                }
            },
            width="stretch",
            height=420,
            theme=None
        )

    st.stop()

col_titulo, col_botao = st.columns([4, 1.4])

with col_titulo:
    st.markdown(
        (
            "<h1 style='color: #7c5cff;'>Task Flow</h1>"
            if secao_atual == "visao_geral"
            else "<h1 style='color: #7c5cff;'>Tarefas</h1>"
        ),
        unsafe_allow_html=True
    )

with col_botao:
    if secao_atual == "tarefas":
        if st.button(
            "NOVA TAREFA",
            key="nova_tarefa",
            use_container_width=True
        ):
            st.session_state["mostrar_formulario_cadastro"] = True

if (
    secao_atual == "tarefas"
    and st.session_state.get("mostrar_formulario_cadastro", False)
):
    with st.form("formulario_tarefa"):
        st.subheader("Cadastrar tarefa")

        titulo = st.text_input("Título")
        prazo = st.date_input(
            "Prazo (opcional)",
            value=None,
            format=FORMATOS_DATA[configuracoes["formato_data"]]["streamlit"]
        )
        prioridade = st.selectbox(
            "Prioridade",
            ["baixa", "média", "alta"],
            index=["baixa", "média", "alta"].index(
                configuracoes["prioridade_padrao"]
            )
        )
        categoria_opcao = st.selectbox(
            "Categoria",
            ["Sem categoria"] + list(opcoes_categorias)
        )
        categoria = (
            None
            if categoria_opcao == "Sem categoria"
            else opcoes_categorias[categoria_opcao]
        )

        enviado = st.form_submit_button("Cadastrar tarefa")
        cancelar_cadastro = st.form_submit_button("Cancelar")

    if cancelar_cadastro:
        st.session_state["mostrar_formulario_cadastro"] = False
        st.rerun()
    elif enviado:
        try:
            gerenciador.cadastrar_tarefa(
                titulo=titulo,
                prazo=prazo.isoformat() if prazo else None,
                prioridade=prioridade,
                categoria=categoria or None
            )
            st.session_state["mostrar_formulario_cadastro"] = False
            st.session_state["cadastro_concluido"] = True
            st.rerun()
        except ValueError as erro:
            st.error(str(erro))

if st.session_state.pop("cadastro_concluido", False):
    st.success("Tarefa cadastrada!")

resumo = gerenciador.contar_tarefas()
todas_as_tarefas = gerenciador.filtrar_tarefas()

atrasadas = sum(
    1
    for tarefa in todas_as_tarefas
    if gerenciador.tarefa_esta_atrasada(tarefa)
)

def filtrar_por_indicador(status):
    st.session_state["secao_atual"] = "tarefas"
    st.session_state["filtro_status"] = status
    st.session_state["filtro_prioridade"] = "Todas"
    st.session_state["filtro_categoria_opcao"] = "Todas"
    st.rerun()


if secao_atual == "visao_geral":
    col_pendentes, col_concluidas, col_atrasadas = st.columns(3)

    if col_pendentes.button(
        f"**PENDENTES**\n\n{resumo['pendentes']}",
        key="indicador_pendentes",
        use_container_width=True
    ):
        filtrar_por_indicador("Pendente")

    if col_concluidas.button(
        f"**CONCLUÍDAS**\n\n{resumo['concluidas']}",
        key="indicador_concluidas",
        use_container_width=True
    ):
        filtrar_por_indicador("Concluída")

    if col_atrasadas.button(
        f"**ATRASADAS**\n\n{atrasadas}",
        key="indicador_atrasadas",
        use_container_width=True
    ):
        filtrar_por_indicador("Atrasada")

    st.stop()

_, col_botao_filtros = st.columns([5, 1])

with col_botao_filtros:
    with st.popover(
        "☷ Filtros",
        key="abrir_filtros",
        use_container_width=True
    ):
        filtro_status = st.selectbox(
            "Status",
            ["Todas", "Pendente", "Concluída", "Atrasada"],
            key="filtro_status",
            format_func=lambda status: {
                "Todas": "⚪ Todas",
                "Pendente": "🔵 Pendente",
                "Concluída": "✅ Concluída",
                "Atrasada": "🔴 Atrasada"
            }[status]
        )
        filtro_prioridade = st.selectbox(
            "Prioridade",
            ["Todas", "baixa", "média", "alta"],
            key="filtro_prioridade",
            format_func=lambda prioridade: {
                "Todas": "⚪ Todas",
                "baixa": "🟢 Baixa",
                "média": "🟡 Média",
                "alta": "🔴 Alta"
            }[prioridade]
        )
        filtro_categoria = st.selectbox(
            "Categoria",
            ["Todas"] + list(opcoes_categorias),
            key="filtro_categoria_opcao"
        )

tarefas = gerenciador.filtrar_tarefas(
    status=(
        None
        if filtro_status in ("Todas", "Atrasada")
        else filtro_status.lower()
    ),
    prioridade=(
        None if filtro_prioridade == "Todas" else filtro_prioridade
    ),
    categoria=(
        None if filtro_categoria == "Todas"
        else opcoes_categorias[filtro_categoria]
    )
)

if filtro_status == "Atrasada":
    tarefas = [
        tarefa
        for tarefa in tarefas
        if gerenciador.tarefa_esta_atrasada(tarefa)
    ]

tarefas_concluidas_ocultas = []
if not configuracoes["mostrar_concluidas"] and filtro_status == "Todas":
    tarefas_concluidas_ocultas = [
        tarefa for tarefa in tarefas if tarefa["concluida"]
    ]
    tarefas = [tarefa for tarefa in tarefas if not tarefa["concluida"]]

if not tarefas:
    if tarefas_concluidas_ocultas:
        st.info(
            "As tarefas concluídas estão ocultas pelas configurações. "
            "Você ainda pode vê-las selecionando Concluída no filtro Status."
        )
    else:
        st.info("Nenhuma tarefa corresponde aos filtros selecionados.")
else:
    larguras_colunas = [4, 1.35, 1.35, 1.5, 2.4]
    colunas_cabecalho = st.columns(
        larguras_colunas,
        gap="small",
        vertical_alignment="center"
    )
    for coluna, titulo_coluna in zip(
        colunas_cabecalho,
        ["Tarefa", "Prazo", "Prioridade", "Status", "Ações"]
    ):
        coluna.markdown(
            f"<div class='task-list-header'>{titulo_coluna}</div>",
            unsafe_allow_html=True
        )

    st.divider()

    for indice, tarefa in enumerate(tarefas):
        prazo_texto = (
            formatar_data(tarefa["prazo"])
            if tarefa["prazo"]
            else "Sem prazo"
        )
        categoria_texto = tarefa["categoria"] or "Sem categoria"
        icone_categoria = obter_icone_categoria(tarefa["categoria"])
        status = "ATRASADA" if gerenciador.tarefa_esta_atrasada(tarefa) else "Concluída" if tarefa["concluida"] else "Pendente"
        cor_status = {
            "ATRASADA": "#ff1744",
            "Concluída": "#00c853",
            "Pendente": "#2979ff"
        }[status]

        chave_edicao = f"mostrar_edicao_{tarefa['id']}"
        chave_confirmacao = f"confirmar_exclusao_{tarefa['id']}"
        (
            col_titulo,
            col_prazo,
            col_prioridade,
            col_status,
            col_acoes
        ) = st.columns(
            larguras_colunas,
            gap="small",
            vertical_alignment="center"
        )

        col_titulo.markdown(f"**{tarefa['titulo']}**")
        col_titulo.caption(f"{icone_categoria} {categoria_texto}")

        cor_prazo = "#ff1744" if status == "ATRASADA" else "inherit"
        col_prazo.markdown(
            (
                f"<span class='task-list-date' "
                f"style='color: {cor_prazo};'>{prazo_texto}</span>"
            ),
            unsafe_allow_html=True
        )

        prioridade_texto = {
            "alta": "🔴 Alta",
            "média": "🟡 Média",
            "baixa": "🟢 Baixa"
        }[tarefa["prioridade"]]
        col_prioridade.write(prioridade_texto)
        col_status.markdown(
            (
                f"<span class='task-status' "
                f"style='background-color: {cor_status};'>{status}</span>"
            ),
            unsafe_allow_html=True
        )

        with col_acoes:
            if st.button(
                "⋮",
                key=f"menu_acoes_{tarefa['id']}",
                help="Ações da tarefa",
                use_container_width=False
            ):
                menu_aberto = st.session_state.get("menu_tarefa_aberto")
                st.session_state["menu_tarefa_aberto"] = (
                    None if menu_aberto == tarefa["id"] else tarefa["id"]
                )

            if (
                st.session_state.get("menu_tarefa_aberto")
                == tarefa["id"]
            ):
                with col_acoes.container(border=True):
                    if st.button(
                        "✏️ Editar",
                        key=f"menu_editar_{tarefa['id']}",
                        use_container_width=True
                    ):
                        st.session_state[chave_edicao] = True
                        st.session_state["menu_tarefa_aberto"] = None

                    if not tarefa["concluida"]:
                        if st.button(
                            "✅ Concluir",
                            key=f"menu_concluir_{tarefa['id']}",
                            use_container_width=True
                        ):
                            st.session_state["menu_tarefa_aberto"] = None
                            try:
                                gerenciador.concluir_tarefa(tarefa["id"])
                                st.rerun()
                            except ValueError as erro:
                                st.error(str(erro))

                    if st.button(
                        "🗑️ Excluir",
                        key=f"menu_excluir_{tarefa['id']}",
                        use_container_width=True
                    ):
                        st.session_state[chave_confirmacao] = True
                        st.session_state["menu_tarefa_aberto"] = None

        if st.session_state.get(chave_confirmacao, False):
            st.warning("Tem certeza que deseja excluir esta tarefa?")
            confirmar_exclusao, cancelar_exclusao = st.columns(2)

            if confirmar_exclusao.button(
                "Sim, excluir",
                key=f"confirmar_{tarefa['id']}"
            ):
                try:
                    gerenciador.excluir_tarefa(tarefa["id"])
                    st.session_state[chave_confirmacao] = False
                    st.rerun()
                except ValueError as erro:
                    st.error(str(erro))

            if cancelar_exclusao.button(
                "Cancelar",
                key=f"cancelar_exclusao_{tarefa['id']}"
            ):
                st.session_state[chave_confirmacao] = False
                st.rerun()

        if st.session_state.get(chave_edicao, False):
            with st.form(f"form_editar_{tarefa['id']}"):
                st.write("Editar tarefa")

                novo_titulo = st.text_input(
                    "Título",
                    value=tarefa["titulo"]
                )
                novo_prazo = st.date_input(
                    "Prazo (opcional)",
                    value=(
                        date.fromisoformat(tarefa["prazo"])
                        if tarefa["prazo"]
                        else None
                    ),
                    format=FORMATOS_DATA[
                        configuracoes["formato_data"]
                    ]["streamlit"]
                )
                nova_prioridade = st.selectbox(
                    "Prioridade",
                    ["baixa", "média", "alta"],
                    index=["baixa", "média", "alta"].index(tarefa["prioridade"])
                )
                categoria_atual = (tarefa["categoria"] or "").strip()
                categoria_atual_opcao = next(
                    (
                        rotulo
                        for rotulo, valor in opcoes_categorias.items()
                        if valor.casefold() == categoria_atual.casefold()
                    ),
                    None
                )
                opcoes_edicao_categoria = (
                    ["Sem categoria"] + list(opcoes_categorias)
                )

                if categoria_atual_opcao is None:
                    if categoria_atual:
                        categoria_atual_opcao = (
                            f"Categoria atual: {categoria_atual}"
                        )
                        opcoes_edicao_categoria.append(
                            categoria_atual_opcao
                        )
                    else:
                        categoria_atual_opcao = "Sem categoria"

                categoria_opcao_edicao = st.selectbox(
                    "Categoria",
                    opcoes_edicao_categoria,
                    index=opcoes_edicao_categoria.index(
                        categoria_atual_opcao
                    )
                )
                nova_categoria = (
                    None
                    if categoria_opcao_edicao == "Sem categoria"
                    else opcoes_categorias.get(
                        categoria_opcao_edicao,
                        categoria_atual
                    )
                )

                salvar_edicao = st.form_submit_button("Salvar alterações")
                cancelar_edicao = st.form_submit_button("Cancelar")

            if cancelar_edicao:
                st.session_state[chave_edicao] = False
                st.rerun()
            elif salvar_edicao:
                try:
                    gerenciador.editar_tarefa(
                        tarefa["id"],
                        novo_titulo,
                        novo_prazo.isoformat() if novo_prazo else None,
                        nova_prioridade,
                        nova_categoria or None
                    )
                    st.session_state[chave_edicao] = False
                    st.rerun()
                except ValueError as erro:
                    st.error(str(erro))

        if indice < len(tarefas) - 1:
            st.divider()

st.markdown("""
<style>
.task-list-header {
    color: #8b949e;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    text-transform: uppercase;
    white-space: nowrap;
}

.task-status {
    display: inline-block;
    border-radius: 999px;
    color: white;
    font-size: 0.72rem;
    font-weight: 700;
    padding: 0.2rem 0.55rem;
    white-space: nowrap;
}

.task-list-date {
    white-space: nowrap;
}

div[class*="st-key-abrir_filtros"] {
    display: flex;
    justify-content: flex-end;
}

div[class*="st-key-abrir_filtros"] [data-testid="stPopoverButton"] {
    width: 150px !important;
}

div[data-testid="stPopoverBody"] {
    translate: calc(-50% + 75px) 0;
}

div[class*="st-key-menu_acoes_"] button {
    display: flex;
    width: 2.5rem !important;
    min-height: 2.5rem;
    padding: 0.25rem;
    align-items: center;
    justify-content: center;
}

div[class*="st-key-menu_acoes_"] [data-testid="stMarkdownContainer"] {
    width: 100%;
}

div[class*="st-key-menu_acoes_"] p {
    width: 100%;
    margin: 0;
    text-align: center;
}

div[class*="st-key-nova_tarefa"] button {
    background-color: #00c853 !important;
    border-color: #00c853 !important;
    color: white !important;
    font-weight: 800 !important;
    letter-spacing: 0.1em;
}

div[class*="st-key-nova_tarefa"] button:hover {
    background-color: #00a844 !important;
    border-color: #00a844 !important;
    color: white !important;
}

</style>
""", unsafe_allow_html=True)

categorias_disponiveis = sorted(
    {
        tarefa["categoria"]
        for tarefa in todas_as_tarefas
        if tarefa["categoria"]
    },
    key=str.casefold
)

titulos_disponiveis = sorted(
    {tarefa["titulo"] for tarefa in todas_as_tarefas},
    key=str.casefold
)

