# ademir_breno_lucio_tp2

Objetivo: EDA completo do *Customer Support Ticket Dataset* e API FastAPI com controles OWASP Top 10 (banco SQLite com SQLModel, `extra='forbid'`, proteção contra BOLA, headers de segurança, CORS e rate limiting), auditada com OWASP ZAP.

## FastAPI Project - Rodando a API

### Requisitos

- Python 3.10+
- pip

### Instalação

1. Acesse a pasta do projeto:
   ```bash
   cd fastapi
   ```

2. Crie e ative um ambiente virtual:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

3. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

### Banco de Dados

O `database.db` já está no repositório. Para recriar e popular o banco:

```bash
python sqlite_database.py
```

| Usuário | Senha | Predictions |
|---------|-------|-------------|
| admin | admin | 1, 2 |
| cliente | cliente123 | 3 |

### Rodando o Servidor

#### Desenvolvimento (uvicorn)

```bash
uvicorn main:app --port 8000 --reload
```

A API estará disponível em `http://127.0.0.1:8000`

#### Documentação Interativa

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

### Endpoints Principais

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| GET | `/health` | Verifica se a API está saudável |
| POST | `/auth/token` | Autenticação e geração de token JWT |
| POST | `/predict` | Endpoint de predição (requer autenticação) |
| GET | `/predictions` | Lista as predições do usuário (requer autenticação) |
| GET | `/predictions/{id}` | Retorna a predição se for do usuário (requer autenticação) |

### Testando com cURL

```bash
# Health check
curl http://127.0.0.1:8000/health

# Obter token de autenticação
curl -X POST "http://127.0.0.1:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin"
```

### Segurança

| Controle | Implementação |
|----------|---------------|
| Campos extras | `extra="forbid"` no body do `/predict` (422) |
| BOLA | `/predictions/{id}` retorna 404 se a predição for de outro usuário |
| Headers | HSTS, X-Frame-Options, X-Content-Type-Options e CSP (sem CSP em `/docs` e `/redoc`) |
| CORS | Apenas `http://localhost:3000` |
| Rate limit | `/auth/token` com 10 requisições por minuto por IP (429) |

O limite de 10/min equivale a uma tentativa a cada 6 segundos, ritmo que uma pessoa digitando a senha não atinge. Um script de força bruta fica limitado a 600 senhas por hora por IP.

### Testes

```bash
pytest -v ../tests
```

Cobrem acesso sem token (401), acesso à predição de outro usuário (404) e campo extra no body (422). Usam os usuários e predições da tabela em "Banco de Dados".

### Estrutura do Projeto

- `data/` - Dataset (customer_support_tickets.csv)
- `eda/` - Notebook do EDA
- `fastapi/main.py` - Ponto de entrada da aplicação FastAPI, CORS e headers de segurança
- `fastapi/routes/` - Rotas da API (auth, predict)
- `fastapi/security/` - Helpers de autenticação JWT e rate limit
- `fastapi/models/` - Modelos de dados (SQLModel e Pydantic)
- `fastapi/database.py` - Conexão com o banco via SQLModel
- `fastapi/sqlite_database.py` - Criação e população do banco (sqlite3)
- `fastapi/database.db` - Banco SQLite
- `fastapi/requirements.txt` - Dependências Python
- `tests/` - Testes pytest
- `zap/` - Relatório do OWASP ZAP e análise dos findings
- `others/` - DFD
