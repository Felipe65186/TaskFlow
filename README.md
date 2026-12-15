# Task Flow

Task Flow é um aplicativo web simples para organizar tarefas do dia a dia.

O projeto foi desenvolvido em Python com Streamlit e usa arquivos JSON para salvar as tarefas e as preferências do usuário.

## Prévia

### Visão geral

![Visão geral do Task Flow](screenshots/TaskFlow1.JPG)

### Lista de tarefas

![Lista de tarefas do Task Flow](screenshots/TaskFlow2.JPG)

## Funcionalidades

- Cadastro de tarefas
- Prazo, prioridade e categoria
- Lista de tarefas pendentes e concluídas
- Edição e exclusão de tarefas
- Confirmação antes de excluir uma tarefa
- Busca por título
- Filtros por status, prioridade e categoria
- Indicadores de tarefas pendentes, concluídas e atrasadas
- Gráfico de tarefas por categoria
- Gráfico de produtividade por data de conclusão
- Tema claro e escuro
- Formato de data configurável
- Backup das tarefas em JSON
- Restauração de tarefas por arquivo JSON

## Tecnologias

- Python
- Streamlit
- Vega-Lite
- JSON
- Git e GitHub

## Como executar o projeto

### 1. Instale o Python

É necessário ter Python 3 instalado no computador.

### 2. Instale o Streamlit

No terminal, dentro da pasta do projeto, execute:

```powershell
pip install streamlit
```

### 3. Inicie o aplicativo

```powershell
streamlit run app.py
```

Depois, abra o endereço mostrado pelo terminal, normalmente:

```text
http://localhost:8501
```

## Arquivos principais

- `app.py`: interface e visualização em Streamlit
- `TaskFlow.py`: cadastro, edição, exclusão, filtros e persistência das tarefas
- `tarefas.json`: tarefas locais do usuário
- `configuracoes.json`: preferências locais do usuário

Os arquivos `tarefas.json` e `configuracoes.json` são locais e não devem ser enviados ao GitHub. Eles estão protegidos pelo `.gitignore`.

## Segurança dos dados

- O projeto não usa banco de dados externo.
- Os dados são armazenados no computador em arquivos JSON.
- É possível baixar um backup das tarefas pela tela de Configurações.
