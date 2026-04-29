# PsicolAgente IA 🧠💬

Sistema web completo de apoio clínico em psicologia com **chat IA**, **RAG** (Retrieval-Augmented Generation), **gerenciamento de pacientes**, **geração de relatórios em PDF** e **painel administrativo**, construído com [Streamlit](https://streamlit.io/), [LangChain](https://www.langchain.com/) e **SQLite**.

---

## Estrutura do Projeto

```
PsicolAgente-main/
├── .env                          # Variáveis de ambiente (NÃO versionar — incluso no .gitignore)
├── .env.example                  # Template de variáveis (sem chaves reais)
├── .gitignore                    # Arquivos excluídos do versionamento
├── .streamlit/
│   └── config.toml               # Configuração do Streamlit (sidebar nav desativada)
├── .github/
│   └── workflows/
│       └── azure-webapps-python.yml  # CI/CD para Azure Web Apps
├── requirements.txt              # Dependências Python
├── data/                         # Gerado automaticamente — NÃO versionar
│   ├── psicolagente.db           # Banco SQLite
│   └── chroma_db/                # Índice vetorial ChromaDB
├── venv/                         # Ambiente virtual — NÃO versionar
└── src/
    ├── main.py                   # Ponto de entrada — roteamento e layout
    ├── config.yaml               # Fallback de chaves (NÃO versionar com chaves reais)
    ├── assets/
    │   └── PsicoAgenteAI.jpg
    ├── auth/
    │   └── auth.py               # Login, sessão e controle de acesso
    ├── database/
    │   └── db.py                 # Inicialização SQLite e todas as queries
    ├── rag/
    │   └── vectorstore.py        # ChromaDB — indexação e busca semântica
    ├── pages/
    │   ├── chat.py               # Chat com IA + histórico + contexto de paciente
    │   ├── patients.py           # Cadastro e listagem de pacientes
    │   ├── knowledge_base.py     # Upload de Markdown e gestão da base RAG
    │   ├── reports.py            # Geração de relatórios PDF com IA
    │   └── admin.py              # Painel admin — usuários, stats, documentos
    └── tests/
        └── test_main.py
```

---

## ⚠️ Segurança — Leia Antes de Continuar

| Arquivo | Status | Ação Necessária |
|---|---|---|
| `.env` | ❌ **Nunca versionar** | Contém chaves reais — protegido pelo `.gitignore` |
| `src/config.yaml` | ❌ **Nunca versionar com chaves** | Protegido pelo `.gitignore` — use `.env` |
| `.env.example` | ✅ Versionado com placeholders | Copie para `.env` e preencha |
| `data/` | ❌ **Nunca versionar** | Banco SQLite com dados clínicos — protegido |
| `venv/` | ❌ **Nunca versionar** | Ambiente virtual local |

> Se você cometeu chaves reais em algum commit, **revogue-as imediatamente** nos dashboards:
> - OpenAI: https://platform.openai.com/account/api-keys
> - Pinecone: https://app.pinecone.io/
> - Google AI: https://makersuite.google.com/app/apikey

---

## Usuários Padrão

| Usuário | Senha padrão (variável de ambiente) | Perfil |
|---------|--------------------------------------|--------|
| Xavier  | `SEED_USER_PASSWORD`  (fallback: `Psic0Angente@#`) | user   |
| admin   | `SEED_ADMIN_PASSWORD` (fallback: `Sup0rte@#`)      | admin  |

> As senhas são armazenadas com hash **bcrypt** — nunca em texto plano no banco.
> Em produção, defina `SEED_USER_PASSWORD` e `SEED_ADMIN_PASSWORD` no `.env`.

---

## Tecnologias

| Pacote | Finalidade |
|---|---|
| `streamlit` | Interface web interativa |
| `langchain` + `langchain-openai` | Orquestração LLM + integração OpenAI |
| `langchain-community` | Conectores (ChromaDB, etc.) |
| `openai` | SDK GPT-3.5-turbo |
| `chromadb` | Banco vetorial para RAG |
| `bcrypt` | Hash seguro de senhas |
| `fpdf2` | Geração de relatórios em PDF |
| `pyyaml` | Leitura do config.yaml |
| `python-dotenv` | Variáveis de ambiente via `.env` |
| `pandas` | Exibição de tabelas |
| `tiktoken` | Tokenização para controle de contexto |

---

## Banco de Dados SQLite — Esquema

```
users          → id, username, password_hash, role, created_at
patients       → id, name, age, gender, diagnosis, notes, created_by, created_at
documents      → id, filename, content, uploaded_by, created_at
chat_history   → id, user_id, patient_id, role, content, created_at
reports        → id, patient_id, title, content, generated_by, created_at
```

O banco é criado automaticamente em `data/psicolagente.db` na primeira execução.

---

## Pré-requisitos

- Python **3.11+**
- Chave de API da [OpenAI](https://platform.openai.com/)
- Git

---

## Configuração e Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/PsicolAgente.git
cd PsicolAgente-main
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

```bash
# Windows
copy .env.example .env

# Linux / macOS
cp .env.example .env
```

Edite o arquivo `.env` com suas chaves reais:

```env
OPENAI_API_KEY=sk-proj-sua-chave-real-aqui
PINECONE_API_KEY=pcsk_sua-chave-pinecone       # opcional
GOOGLE_API_KEY=AIzaSy-sua-chave-google         # opcional

# Altere as senhas padrão antes de subir para produção
SEED_USER_PASSWORD=SuaSenhaSegura@123
SEED_ADMIN_PASSWORD=SuaSenhaAdmin@456
```

> O arquivo `src/config.yaml` é um **fallback** para ambientes que não carregam `.env`.
> Nunca coloque chaves reais nele se for versionar.

---

## Executando

```bash
# Com a venv ativada
python -m streamlit run src/main.py

# Ou com caminho absoluto (Windows, sem ativar venv)
venv\Scripts\python.exe -m streamlit run src\main.py
```

Acesse: **http://localhost:8501**

---

## Versionamento com Git

### Inicializar repositório e primeiro commit

```bash
git init
git add .
git commit -m "feat: initial commit — PsicolAgente IA"
```

### Vincular ao GitHub e enviar

```bash
git remote add origin https://github.com/seu-usuario/PsicolAgente.git
git branch -M main
git push -u origin main
```

### Verificar o que será commitado (antes de cada push)

```bash
# Listar arquivos rastreados pelo git (não deve aparecer .env ou config.yaml com chaves)
git status

# Verificar se arquivos sensíveis estão ignorados
git check-ignore -v .env src/config.yaml data/
```

### Fluxo de trabalho recomendado

```bash
# Criar branch para nova feature
git checkout -b feature/nome-da-feature

# Trabalhar, depois commitar
git add .
git commit -m "feat: descrição da mudança"

# Enviar branch e abrir PR
git push origin feature/nome-da-feature
```

---

## Funcionalidades

### 🔐 Autenticação
- Tela de login com usuário e senha
- Senhas armazenadas com **bcrypt**
- Sessão gerenciada via `st.session_state`
- Dois perfis: `user` (acesso padrão) e `admin` (acesso completo)
- Proteção em 3 camadas: menu condicional, botão desabilitado e `require_admin()` no backend

### 💬 Chat com IA
- Interface de chat estilo ChatGPT com histórico persistido no SQLite
- Vinculação de sessão a um **paciente específico**
- **RAG automático**: documentos indexados consultados a cada mensagem
- Janela de 20 mensagens no histórico para controle de tokens
- Histórico separado por usuário e por paciente

### 👥 Gerenciamento de Pacientes
- Cadastro com: nome, idade, sexo, diagnóstico/CID, notas clínicas
- Listagem expansível por paciente
- Dados injetados automaticamente no system prompt do chat

### 📚 Base de Conhecimento (RAG)
- Upload de arquivos **Markdown (.md)**
- Fragmentação automática com `RecursiveCharacterTextSplitter` (chunks de 800 tokens, overlap 100)
- Vetorização com **OpenAI Embeddings** + armazenamento no **ChromaDB**
- Consulta semântica a cada mensagem do chat

### 📊 Relatórios
- 6 tipos de relatório (Evolução Clínica, Perfil Psicológico, Plano Terapêutico, Avaliação de Risco, Encaminhamento, Laudo)
- Geração via GPT-3.5-turbo (temperatura 0.3)
- **Download em PDF** formatado com fpdf2 (caracteres Unicode normalizados para latin-1)
- Relatórios salvos no SQLite

### ⚙️ Painel Administrativo _(admin only)_
- Listagem e criação de usuários
- Estatísticas do sistema
- Listagem global de documentos RAG

---

## Fluxo de Carregamento de Credenciais

```
.env  →  variável de ambiente OS  →  src/config.yaml (fallback)
```

---

## Deploy no Azure (CI/CD)

O arquivo [.github/workflows/azure-webapps-python.yml](.github/workflows/azure-webapps-python.yml) configura deploy automático para o **Azure App Service** a cada push na branch `main`.

**Passos:**

1. Crie um Azure Web App (Python 3.11+)
2. No repositório GitHub, vá em **Settings → Secrets and variables → Actions** e crie:

| Secret | Valor |
|---|---|
| `AZURE_WEBAPP_PUBLISH_PROFILE` | Publish Profile do Azure App Service |
| `OPENAI_API_KEY` | Sua chave OpenAI |
| `PINECONE_API_KEY` | Sua chave Pinecone (opcional) |
| `GOOGLE_API_KEY` | Sua chave Google AI (opcional) |
| `SEED_USER_PASSWORD` | Senha do usuário Xavier |
| `SEED_ADMIN_PASSWORD` | Senha do usuário admin |

3. Altere `AZURE_WEBAPP_NAME` no arquivo do workflow
4. Configure as variáveis de ambiente no painel do Azure App Service também

---

## Segurança (OWASP)

| Controle | Implementação |
|---|---|
| Senhas com hash | bcrypt com salt único por usuário |
| Chaves de API fora do código | `.env` + `.gitignore` + variáveis de ambiente |
| Controle de acesso | `require_login()` e `require_admin()` em rotas protegidas |
| Integridade relacional | `PRAGMA foreign_keys = ON` no SQLite |
| Validação de entrada | Formulários validados antes de persistir |
| Dados sensíveis | `data/` excluído do versionamento |

---

## Fluxograma Técnico da Arquitetura

![Fluxograma Tecnico da Arquitetura](docs/fluxograma-tecnico.png)

```mermaid
flowchart LR
        U[Usuario Web] --> UI[Streamlit UI]

        subgraph APP[Camada de Aplicacao]
            UI --> AUTH[Auth Service]
            UI --> CHAT[Chat Service]
            UI --> PAT[Patients Service]
            UI --> KB[Knowledge Base Service]
            UI --> REP[Reports Service]
            UI --> ADM[Admin Service]
        end

        subgraph DATA[Camada de Dados]
            DB[(SQLite)]
            VS[(ChromaDB)]
        end

        subgraph AI[Camada de IA]
            EMB[Embeddings OpenAI]
            LLM[LLM OpenAI Chat]
        end

        AUTH --> DB
        PAT --> DB
        ADM --> DB

        KB --> DB
        KB --> EMB
        EMB --> VS

        CHAT --> DB
        CHAT --> VS
        CHAT --> LLM
        VS --> CHAT
        DB --> CHAT

        REP --> DB
        REP --> LLM
        REP --> PDF[Gerador PDF]
        PDF --> OUT[Download de Relatorio]

        AUTH --> SESSION[Session State]
        SESSION --> UI
```

---

## Licença

MIT

---

## Estrutura do Projeto

```
PsicolAgente-main/
├── .env                          # Variáveis de ambiente (NÃO versionar)
├── .env.example                  # Template de variáveis
├── .github/
│   └── workflows/
│       └── azure-webapps-python.yml  # CI/CD para Azure Web Apps
├── requirements.txt              # Dependências Python
├── data/
│   ├── psicolagente.db           # Banco SQLite (gerado automaticamente)
│   └── chroma_db/                # Índice vetorial ChromaDB (gerado automaticamente)
├── venv/                         # Ambiente virtual (não versionar)
└── src/
    ├── main.py                   # Ponto de entrada — roteamento e layout
    ├── config.yaml               # Fallback de chaves de API
    ├── assets/
    │   └── PsicoAgenteAI.jpg
    ├── auth/
    │   └── auth.py               # Login, sessão e controle de acesso
    ├── database/
    │   └── db.py                 # Inicialização SQLite e todas as queries
    ├── rag/
    │   └── vectorstore.py        # ChromaDB — indexação e busca semântica
    ├── pages/
    │   ├── chat.py               # Chat com IA + histórico + contexto de paciente
    │   ├── patients.py           # Cadastro e listagem de pacientes
    │   ├── knowledge_base.py     # Upload de Markdown e gestão da base RAG
    │   ├── reports.py            # Geração de relatórios PDF com IA
    │   └── admin.py              # Painel admin — usuários, stats, documentos
    └── tests/
        └── test_main.py
```

---

## Usuários Padrão

| Usuário | Senha          | Perfil |
|---------|----------------|--------|
| Xavier  | `Psic0Angente@#` | user   |
| admin   | `Sup0rte@#`    | admin  |

> As senhas são armazenadas com hash **bcrypt** — nunca em texto plano.

---

## Tecnologias

| Pacote | Finalidade |
|---|---|
| `streamlit` | Interface web interativa |
| `langchain` + `langchain-openai` | Orquestração LLM + integração OpenAI |
| `langchain-community` | Conectores (ChromaDB, etc.) |
| `openai` | SDK GPT-3.5-turbo |
| `chromadb` | Banco vetorial para RAG |
| `bcrypt` | Hash seguro de senhas |
| `fpdf2` | Geração de relatórios em PDF |
| `pyyaml` | Leitura do config.yaml |
| `python-dotenv` | Variáveis de ambiente via `.env` |
| `pandas` | Exibição de tabelas |
| `tiktoken` | Tokenização para controle de contexto |

---

## Banco de Dados SQLite — Esquema

```
users          → id, username, password_hash, role, created_at
patients       → id, name, age, gender, diagnosis, notes, created_by, created_at
documents      → id, filename, content, uploaded_by, created_at
chat_history   → id, user_id, patient_id, role, content, created_at
reports        → id, patient_id, title, content, generated_by, created_at
```

O banco é criado automaticamente em `data/psicolagente.db` na primeira execução.

---

## Pré-requisitos

- Python **3.10+**
- Chave de API da [OpenAI](https://platform.openai.com/)

---

## Configuração

### 1. Clone o repositório

```bash
git clone https://github.com/seu-usuario/PsicolAgente.git
cd PsicolAgente-main
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

```bash
cp .env.example .env
```

Edite `.env`:

```
OPENAI_API_KEY=sk-sua-chave-aqui
```

---

## Executando

```bash
python -m streamlit run src/main.py
```

Acesse: **http://localhost:8501**

---

## Funcionalidades

### 🔐 Autenticação
- Tela de login com usuário e senha
- Senhas armazenadas com **bcrypt**
- Sessão gerenciada via `st.session_state`
- Dois perfis: `user` (acesso padrão) e `admin` (acesso completo)

### 💬 Chat com IA
- Interface de chat estilo ChatGPT com histórico persistido no SQLite
- Vinculação de sessão a um **paciente específico**
- **RAG automático**: os documentos indexados são consultados a cada mensagem e injetados no contexto do LLM
- Janela de 20 mensagens no histórico para controle de tokens
- Histórico separado por usuário e por paciente

### 👥 Gerenciamento de Pacientes
- Cadastro com: nome, idade, sexo, diagnóstico/CID, notas clínicas
- Listagem expansível por paciente
- Dados do paciente injetados automaticamente no system prompt do chat

### 📚 Base de Conhecimento (RAG)
- Upload de arquivos **Markdown (.md)**
- Fragmentação automática com `RecursiveCharacterTextSplitter` (chunks de 800 tokens, overlap 100)
- Vetorização com **OpenAI Embeddings** e armazenamento no **ChromaDB**
- Consulta semântica a cada pergunta do chat
- Histórico de documentos indexados no SQLite

### 📊 Relatórios
- 6 tipos de relatório disponíveis (Evolução Clínica, Perfil Psicológico, Plano Terapêutico, Avaliação de Risco, Encaminhamento, Laudo)
- Contexto montado automaticamente com dados do paciente + histórico de sessões
- Geração via GPT-3.5-turbo com temperatura baixa (0.3) para maior objetividade
- **Download em PDF** formatado com fpdf2
- Relatórios salvos no SQLite e acessíveis na aba "Salvos"

### ⚙️ Painel Administrativo _(admin only)_
- Listagem de todos os usuários
- Criação de novos usuários com escolha de perfil
- Estatísticas do sistema (usuários, pacientes, documentos, mensagens, relatórios)
- Listagem global de documentos RAG

---

## Fluxo de Carregamento de Credenciais

```
.env  →  variável de ambiente OS  →  config.yaml (fallback)
```

---

## Deploy no Azure (CI/CD)

O arquivo [.github/workflows/azure-webapps-python.yml](.github/workflows/azure-webapps-python.yml) configura deploy automático para o **Azure App Service** a cada push na branch `main`.

**Passos:**
1. Crie um Azure Web App (Python 3.10+)
2. Adicione o secret `AZURE_WEBAPP_PUBLISH_PROFILE` no repositório GitHub
3. Altere `AZURE_WEBAPP_NAME` no workflow
4. Configure `OPENAI_API_KEY` nas variáveis de ambiente do App Service

---

## Segurança

- Senhas com hash **bcrypt** (salt único por usuário)
- Chaves de API via `.env` (nunca no código)
- `PRAGMA foreign_keys = ON` no SQLite
- Controle de acesso por perfil (`require_login`, `require_admin`)
- Validação de entrada em todos os formulários

Adicione ao `.gitignore`:
```
.env
src/config.yaml
venv/
data/
```

---

## Fluxograma Técnico da Arquitetura

Imagem renderizada do fluxograma:

![Fluxograma Tecnico da Arquitetura](docs/fluxograma-tecnico.png)

```mermaid
flowchart LR
        U[Usuario Web] --> UI[Streamlit UI]

        subgraph APP[Camada de Aplicacao]
            UI --> AUTH[Auth Service]
            UI --> CHAT[Chat Service]
            UI --> PAT[Patients Service]
            UI --> KB[Knowledge Base Service]
            UI --> REP[Reports Service]
            UI --> ADM[Admin Service]
        end

        subgraph DATA[Camada de Dados]
            DB[(SQLite)]
            VS[(ChromaDB)]
        end

        subgraph AI[Camada de IA]
            EMB[Embeddings OpenAI]
            LLM[LLM OpenAI Chat]
        end

        AUTH --> DB
        PAT --> DB
        ADM --> DB

        KB --> DB
        KB --> EMB
        EMB --> VS

        CHAT --> DB
        CHAT --> VS
        CHAT --> LLM
        VS --> CHAT
        DB --> CHAT

        REP --> DB
        REP --> LLM
        REP --> PDF[Gerador PDF]
        PDF --> OUT[Download de Relatorio]

        AUTH --> SESSION[Session State]
        SESSION --> UI
```

---

## BPMN Textual (Processo de Negocio)

### Pool: Sistema PsicolAgente

### Lane: Usuario
1. Inicia acesso ao sistema.
2. Informa login e senha.
3. Seleciona modulo desejado.
4. Envia pergunta no chat ou executa acao administrativa/assistencial.
5. Faz download de relatorio (quando aplicavel).
6. Realiza logout.

### Lane: Interface Streamlit
1. Exibe tela de login.
2. Encaminha credenciais para autenticacao.
3. Exibe menu conforme perfil (user/admin).
4. Recebe entradas do usuario por modulo.
5. Renderiza respostas, tabelas, formularios e arquivos para download.

### Lane: Servico de Autenticacao
1. Recebe credenciais.
2. Consulta usuario no banco.
3. Valida hash de senha com bcrypt.
4. Se invalido: retorna erro de autenticacao.
5. Se valido: cria sessao e perfil de acesso.

### Lane: Servico de Pacientes
1. Recebe requisicoes de cadastro/consulta.
2. Valida campos clinicos.
3. Persiste ou consulta dados no SQLite.
4. Retorna dados estruturados para UI e para contexto clinico do chat/relatorio.

### Lane: Servico de Base de Conhecimento (RAG)
1. Recebe upload de arquivos Markdown.
2. Extrai texto e metadados.
3. Salva documento no SQLite.
4. Fragmenta texto em chunks.
5. Solicita embeddings.
6. Indexa vetores no ChromaDB.
7. Disponibiliza busca semantica para chat.

### Lane: Servico de Chat Clinico
1. Recebe pergunta do usuario.
2. Obtem paciente selecionado e historico recente.
3. Consulta contexto semantico no ChromaDB.
4. Monta prompt com contexto clinico do paciente, historico de conversa e trechos relevantes da base RAG.
5. Envia prompt ao LLM.
6. Recebe resposta.
7. Persiste pergunta/resposta no SQLite.
8. Retorna resposta para interface.

### Lane: Servico de Relatorios
1. Recebe solicitacao de relatorio por tipo.
2. Coleta dados do paciente e historico de interacoes.
3. Gera conteudo com LLM (temperatura baixa).
4. Salva relatorio no SQLite.
5. Converte conteudo para PDF.
6. Entrega arquivo para download.

### Lane: Servico de Administracao
1. Verifica permissao de perfil admin.
2. Permite gestao de usuarios (criar/listar).
3. Exibe estatisticas gerais do sistema.
4. Exibe documentos da base de conhecimento.

### Lane: Banco de Dados SQLite
1. Armazena usuarios, pacientes, documentos, historico de chat e relatorios.
2. Garante integridade relacional (foreign keys).

### Lane: Armazenamento Vetorial ChromaDB
1. Armazena embeddings dos chunks.
2. Executa similaridade semantica para recuperacao de contexto.

### Lane: Provedor de IA (OpenAI)
1. Gera embeddings para indexacao RAG.
2. Gera respostas de chat.
3. Gera conteudo de relatorios.

### Eventos e Gateways Principais
1. Evento inicial: usuario acessa sistema.
2. Gateway exclusivo: credenciais validas?
3. Gateway exclusivo: modulo selecionado.
4. Gateway exclusivo no admin: perfil e admin?
5. Evento final: logout e encerramento da sessao.

---

## Licença

MIT
