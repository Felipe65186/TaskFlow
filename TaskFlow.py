from datetime import date, datetime
from uuid import uuid4
import json
from pathlib import Path

ARQUIVO_TAREFAS = Path(__file__).with_name("tarefas.json")


def carregar_tarefas():
    if not ARQUIVO_TAREFAS.exists():
        return []

    with ARQUIVO_TAREFAS.open("r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    if not isinstance(dados, list):
        raise ValueError("O arquivo JSON deve conter uma lista de tarefas.")

    return dados


def salvar_tarefas(tarefas):
    with ARQUIVO_TAREFAS.open("w", encoding="utf-8") as arquivo:
        json.dump(tarefas, arquivo, ensure_ascii=False, indent=4)


tarefas = carregar_tarefas()

def validar_titulo(titulo):
    if not isinstance(titulo, str) or not titulo.strip():
        raise ValueError("O título não pode ficar vazio.")

    return titulo.strip()

def validar_prioridade(prioridade):
    if not isinstance(prioridade, str):
        raise ValueError("A prioridade precisa ser um texto.")

    prioridade = prioridade.strip().lower()
    prioridades_validas = ("baixa", "média", "alta")

    if prioridade not in prioridades_validas:
        raise ValueError("A prioridade deve ser baixa, média ou alta.")

    return prioridade

def validar_prazo(prazo):
    if prazo is None or prazo == "":
        return None

    if not isinstance(prazo, str):
        raise ValueError("O prazo deve ser um texto no formato AAAA-MM-DD.")

    try:
        datetime.strptime(prazo, "%Y-%m-%d")
    except ValueError:
        raise ValueError("O prazo deve estar no formato AAAA-MM-DD.")

    return prazo

def cadastrar_tarefa(titulo, prazo=None, prioridade="média", categoria=None):
    titulo = validar_titulo(titulo)
    prazo = validar_prazo(prazo)
    prioridade = validar_prioridade(prioridade)

    nova_tarefa = {
        "id": str(uuid4()),
        "titulo": titulo,
        "prazo": prazo,
        "prioridade": prioridade,
        "categoria": categoria,
        "concluida": False,
        "data_conclusao": None
    }

    tarefas.append(nova_tarefa)
    salvar_tarefas(tarefas)
    return nova_tarefa

def tarefa_esta_atrasada(tarefa):
    if tarefa["concluida"] or tarefa["prazo"] is None:
        return False

    prazo = datetime.strptime(tarefa["prazo"], "%Y-%m-%d").date()
    return prazo < date.today()

def listar_tarefas():
    if not tarefas:
        print("Ainda não há tarefas cadastradas.")
        return

    for tarefa in tarefas:
        prazo = tarefa["prazo"] or "Sem prazo"
        categoria = tarefa["categoria"] or "Sem categoria"
        status = "Concluída" if tarefa["concluida"] else "Pendente"
        aviso_atraso = " (ATRASADA)" if tarefa_esta_atrasada(tarefa) else ""

        print(f"ID: {tarefa['id']}")
        print(f"Título: {tarefa['titulo']}")
        print(f"Prazo: {prazo}")
        print(f"Prioridade: {tarefa['prioridade']}")
        print(f"Categoria: {categoria}")
        print(f"Status: {status}{aviso_atraso}")
        print("-" * 30)

def concluir_tarefa(id_tarefa):
    for tarefa in tarefas:
        if tarefa["id"] == id_tarefa:
            if not tarefa["concluida"]:
                tarefa["concluida"] = True
                tarefa["data_conclusao"] = date.today().isoformat()
            salvar_tarefas(tarefas)
            return tarefa

    raise ValueError("Não foi encontrada uma tarefa com esse ID.")

def excluir_tarefa(id_tarefa):
    for indice, tarefa in enumerate(tarefas):
        if tarefa["id"] == id_tarefa:
            tarefa_removida = tarefas.pop(indice)
            salvar_tarefas(tarefas)
            return tarefa_removida

    raise ValueError("Não foi encontrada uma tarefa com esse ID.")

def excluir_todas_tarefas():
    salvar_tarefas([])
    tarefas.clear()

def validar_data_conclusao(data_conclusao):
    if data_conclusao is None or data_conclusao == "":
        return None

    if not isinstance(data_conclusao, str):
        raise ValueError("A data de conclusão deve ser um texto AAAA-MM-DD.")

    try:
        datetime.strptime(data_conclusao, "%Y-%m-%d")
    except ValueError:
        raise ValueError("A data de conclusão deve estar no formato AAAA-MM-DD.")

    return data_conclusao

def validar_tarefas_restauradas(dados):
    if not isinstance(dados, list):
        raise ValueError("O arquivo JSON deve conter uma lista de tarefas.")

    tarefas_validas = []
    ids_validos = set()
    campos_obrigatorios = (
        "id",
        "titulo",
        "prazo",
        "prioridade",
        "categoria",
        "concluida"
    )

    for indice, tarefa in enumerate(dados, start=1):
        if not isinstance(tarefa, dict):
            raise ValueError(f"A tarefa {indice} precisa ser um objeto JSON.")

        campos_ausentes = [
            campo for campo in campos_obrigatorios if campo not in tarefa
        ]
        if campos_ausentes:
            raise ValueError(
                f"A tarefa {indice} está sem os campos: "
                f"{', '.join(campos_ausentes)}."
            )

        try:
            id_tarefa = tarefa["id"]
            if not isinstance(id_tarefa, str) or not id_tarefa.strip():
                raise ValueError("O ID da tarefa não pode ficar vazio.")
            id_tarefa = id_tarefa.strip()
            if id_tarefa in ids_validos:
                raise ValueError("O arquivo possui IDs de tarefa duplicados.")

            titulo = validar_titulo(tarefa["titulo"])
            prazo = validar_prazo(tarefa["prazo"])
            prioridade = validar_prioridade(tarefa["prioridade"])
            categoria = tarefa["categoria"]
            if categoria is not None and not isinstance(categoria, str):
                raise ValueError("A categoria precisa ser um texto ou nula.")
            if categoria is not None:
                categoria = categoria.strip() or None

            concluida = tarefa["concluida"]
            if not isinstance(concluida, bool):
                raise ValueError(
                    "O status concluída precisa ser verdadeiro ou falso."
                )

            data_conclusao = validar_data_conclusao(
                tarefa.get("data_conclusao")
            )
            if data_conclusao and not concluida:
                raise ValueError(
                    "Uma tarefa pendente não pode ter data de conclusão."
                )
        except ValueError as erro:
            raise ValueError(f"Tarefa {indice}: {erro}") from erro

        ids_validos.add(id_tarefa)
        tarefas_validas.append(
            {
                "id": id_tarefa,
                "titulo": titulo,
                "prazo": prazo,
                "prioridade": prioridade,
                "categoria": categoria,
                "concluida": concluida,
                "data_conclusao": data_conclusao
            }
        )

    return tarefas_validas

def restaurar_tarefas(dados):
    tarefas_restauradas = validar_tarefas_restauradas(dados)
    salvar_tarefas(tarefas_restauradas)
    tarefas[:] = tarefas_restauradas
    return tarefas

def editar_tarefa(id_tarefa, novo_titulo, novo_prazo, nova_prioridade, nova_categoria):
    for tarefa in tarefas:
        if tarefa["id"] == id_tarefa:
            titulo_validado = validar_titulo(novo_titulo)
            prazo_validado = validar_prazo(novo_prazo)
            prioridade_validada = validar_prioridade(nova_prioridade)

            tarefa["titulo"] = titulo_validado
            tarefa["prazo"] = prazo_validado
            tarefa["prioridade"] = prioridade_validada
            tarefa["categoria"] = nova_categoria

            salvar_tarefas(tarefas)
            return tarefa

    raise ValueError("Não foi encontrada uma tarefa com esse ID.")

def contar_tarefas():
    pendentes = 0
    concluidas = 0

    for tarefa in tarefas:
        if tarefa["concluida"]:
            concluidas += 1
        else:
            pendentes += 1

    return {
        "pendentes": pendentes,
        "concluidas": concluidas
    }

def filtrar_tarefas(status=None, prioridade=None, categoria=None):
    if status is not None:
        status = status.strip().lower()
        if status not in ("pendente", "concluída"):
            raise ValueError("O status deve ser pendente ou concluída.")

    if prioridade is not None:
        prioridade = validar_prioridade(prioridade)

    if categoria is not None:
        categoria = categoria.strip().casefold()
        if not categoria:
            categoria = None

    resultado = []

    for tarefa in tarefas:
        if status == "pendente" and tarefa["concluida"]:
            continue

        if status == "concluída" and not tarefa["concluida"]:
            continue

        if prioridade is not None and tarefa["prioridade"] != prioridade:
            continue

        categoria_tarefa = (tarefa["categoria"] or "").strip().casefold()
        if categoria is not None and categoria_tarefa != categoria:
            continue

        resultado.append(tarefa)

    return resultado
