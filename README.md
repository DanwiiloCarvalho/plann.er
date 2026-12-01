# Plann.er

Backend em FastAPI para planejamento de viagens, construído com Clean Architecture. O Plann.er permite criar viagens, convidar participantes, confirmar presença e organizar atividades e links úteis de cada viagem.

## Funcionalidades

- **Gerenciamento de viagens** - Crie viagens, consulte detalhes e confirme viagens.
- **Convites para participantes** - Adicione convidados por e-mail e confirme a participação.
- **Atividades** - Agende atividades dentro do período da viagem.
- **Links** - Anexe links relevantes a uma viagem confirmada.
- **Notificações por e-mail** - Envio de e-mails de confirmação em background via SMTP.
- **Persistência assíncrona** - Armazenamento em PostgreSQL com SQLAlchemy assíncrono e migrações Alembic.

## Stack Tecnológica

- [Python](https://www.python.org/) 3.14+
- [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/)
- [SQLAlchemy](https://www.sqlalchemy.org/) (async) + [asyncpg](https://github.com/MagicStack/asyncpg)
- [PostgreSQL](https://www.postgresql.org/)
- [Alembic](https://alembic.sqlalchemy.org/) para migrações
- [Pydantic](https://docs.pydantic.dev/) / pydantic-settings para validação e configuração
- [pytest](https://docs.pytest.org/) + pytest-asyncio + httpx para testes

## Arquitetura

O projeto segue uma estrutura baseada em Clean Architecture:

```text
app/
├── domain/              # Entidades, value objects, exceções, portas
│   └── ports/           # Portas de entrada (casos de uso) e saída (repos, UoW, notificações)
├── application/         # Casos de uso e DTOs
├── adapters/
│   ├── inbound/         # Rotas FastAPI, schemas e wiring de dependências
│   └── outbound/        # Modelos/repositórios/mappers SQLAlchemy, adapters de e-mail
└── infrastructure/      # Configurações, engine/sessão do banco, unit of work
```

Principais padrões utilizados no código:

- **Ports and Adapters** para manter a lógica de domínio/aplicação independente de frameworks.
- **Unit of Work** (`SqlAlchemyUnitOfWork`) para controle de transações.
- **Repository Pattern** com implementações SQLAlchemy por trás de portas do domínio.
- **Mappers** para conversão entre entidades de domínio e modelos de persistência.

## Como Começar

### Pré-requisitos

- Python 3.14+ (o Dev Container usa Python 3.14)
- PostgreSQL 17+ (ou Docker)
- `pip`

### Opção 1: Dev Container (recomendado)

O repositório inclui configuração de Dev Container com a aplicação e dois serviços PostgreSQL:

| Serviço | Finalidade | Porta interna | Porta no host |
| --- | --- | ---: | ---: |
| `app` | Container de desenvolvimento | - | - |
| `db` | Banco de desenvolvimento | 5432 | 5434 |
| `db-test` | Banco de testes | 5432 | 5433 |

1. Abra o repositório no VS Code Dev Containers.
2. Aguarde a construção e inicialização do container.
3. Instale as dependências e configure as variáveis de ambiente.

Você também pode iniciar os serviços manualmente:

```bash
docker compose -f .devcontainer/docker-compose.yml up -d
```

### Opção 2: Configuração local

1. Clone o repositório e crie um ambiente virtual:

```bash
git clone <repository-url>
cd plann.er
python -m venv .venv
source .venv/bin/activate
```

2. Instale as dependências:

```bash
pip install -r requirements.txt
```

3. Crie um arquivo `.env` na raiz do projeto.

## Configuração

A aplicação lê as configurações do arquivo `.env` via `pydantic-settings`. Exemplo:

```env
APP_HOST=localhost
APP_PORT=8000
DATABASE_URL=postgresql+asyncpg://postgres:postgres@db:5432/planner
TEST_DATABASE_URL=postgresql+asyncpg://postgres:postgres@db-test:5432/planner_test
API_PREFIX=/api
OWNER_NAME=Seu Nome
EMAIL_USERNAME=seu-usuario-smtp
EMAIL_PASSWORD=sua-senha-smtp
```

> [!IMPORTANT]
> Não faça commit de credenciais reais. O adapter SMTP está atualmente configurado para o SMTP de teste da Ethereal (`smtp.ethereal.email:587`).

## Migrações do Banco de Dados

A aplicação **não** cria tabelas automaticamente. Aplique as migrações do Alembic antes de iniciar a API:

```bash
alembic upgrade head
```

Para criar uma nova migração após alterações nos modelos:

```bash
alembic revision --autogenerate -m "descrição"
```

> [!NOTE]
> Execute os comandos do Alembic a partir da raiz do repositório. A autogeração depende dos modelos importados em `alembic/env.py`.

## Executando a Aplicação

Inicie o servidor FastAPI após configurar o banco de dados e aplicar as migrações:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

A API ficará disponível em:

- Base da API: `http://localhost:8000/api`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Visão Geral da API

Todas as rotas possuem o prefixo `/api/trips`.

| Método | Caminho | Descrição | Status |
| --- | --- | --- | ---: |
| `POST` | `/api/trips` | Cria uma nova viagem | 201 |
| `GET` | `/api/trips/{trip_id}` | Obtém detalhes da viagem | 200 |
| `POST` | `/api/trips/{trip_id}/confirm` | Confirma uma viagem | 204 |
| `POST` | `/api/trips/{trip_id}/links` | Adiciona um link a uma viagem confirmada | 201 |
| `POST` | `/api/trips/{trip_id}/activities` | Adiciona uma atividade a uma viagem confirmada | 201 |
| `POST` | `/api/trips/{trip_id}/emails_to_invite` | Adiciona um e-mail de convite | 201 |
| `POST` | `/api/trips/{trip_id}/emails_to_invite/{email_to_invite_id}/confirm` | Confirma a presença do participante | 204 |
| `GET` | `/api/trips/{trip_id}/emails_to_invite` | Lista e-mails convidados | 200 |
| `GET` | `/api/trips/{trip_id}/activities` | Lista atividades da viagem | 200 |

### Exemplo: Criar uma viagem

```bash
curl -X POST "http://localhost:8000/api/trips" \
  -H "Content-Type: application/json" \
  -d '{
    "destination": "Florianópolis, SC",
    "start_date": "2026-12-20",
    "end_date": "2026-12-27",
    "owner_name": "Maria Silva",
    "owner_email": "maria@example.com",
    "emails_to_invite": [
      { "email_to_invite": "convidado@example.com" }
    ]
  }'
```

## Testes

A suíte de testes usa `pytest` com suporte assíncrono. A configuração padrão inclui um fixture de setup de banco com escopo de sessão, portanto o banco de testes precisa estar acessível.

```bash
# Executar todos os testes
pytest

# Executar um arquivo de teste específico
pytest tests/application/use_cases/test_create_trip_use_case.py

# Executar com cobertura
pytest --cov=app
```

> [!IMPORTANT]
> O `pytest` espera que `TEST_DATABASE_URL` aponte para uma instância PostgreSQL em execução. No setup do Dev Container, esse serviço é o `db-test`.

## Estrutura do Projeto

```text
.
├── alembic/                 # Ambiente e versões de migração
├── app/
│   ├── adapters/            # Adapters de entrada API e saída DB/e-mail
│   ├── application/         # Casos de uso e DTOs
│   ├── domain/              # Entidades, value objects, exceções, portas
│   ├── infrastructure/      # Configuração, sessão DB, unit of work
│   └── main.py              # Ponto de entrada da aplicação FastAPI
├── tests/                   # Testes de aplicação/casos de uso
├── .devcontainer/           # Configuração de Dev Container e Docker Compose
├── alembic.ini
├── pytest.ini
└── requirements.txt
```
