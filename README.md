# ademir_breno_lucio_tp3

Objetivo: EDA completo do *Customer Support Ticket Dataset* e API FastAPI com controles OWASP Top 10 (banco SQLite com SQLModel, `extra='forbid'`, proteção contra BOLA, headers de segurança, CORS e rate limiting), auditada com OWASP ZAP.

## FastAPI Project - Rodando a API

### Requisitos

- Python 3.12 (versão usada nos testes e no CI; `pandas 3` e `numpy 2.5` exigem 3.11+)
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

Na raiz do repositório (com as dependências instaladas):

```bash
pytest tests/ -v
```

A suíte tem 50 casos organizados por aspecto de segurança:

| Arquivo | Aspecto | O que verifica |
|---------|---------|----------------|
| `tests/test_auth.py` | Autenticação | Login válido (200 + JWT com `sub` e `exp`), senha errada e usuário inexistente (401, mesma resposta nos dois casos), campos ausentes (422), SQL injection (401) |
| `tests/test_authorization_bola.py` | Autorização / BOLA | Usuário não lê predição de outro (404, sem vazar conteúdo), nos dois sentidos; 404 idêntico para ID alheio e inexistente; listagem só com as próprias; predição nova não aparece para outro usuário; `owner_id` no body é rejeitado |
| `tests/test_input_validation.py` | Validação de entrada | Campos extras (422 `extra_forbidden`), campo ausente, tipos errados, texto vazio / acima de 2000 caracteres, JSON malformado, ID não inteiro, entrada rejeitada não é gravada |
| `tests/test_rate_limit.py` | Rate limiting | 10 requisições em `/auth/token` passam; a 11ª retorna 429 com `Rate limit exceeded`; senha correta também é bloqueada após o limite; `/health` não é afetado |
| `tests/test_protected_routes.py` | Rota protegida | Sem token, token lixo, esquema errado, assinatura com outra chave, token expirado, `alg=none` e usuário removido retornam 401 em `/predict`, `/predictions` e `/predictions/{id}` |

`tests/conftest.py` dá a cada teste um banco SQLite temporário (recriado por `sqlite_database.create_db`) e zera o rate limiter. Assim os testes são independentes entre si, não dependem da ordem e **não alteram o `database.db` versionado**.

### Integração contínua

O workflow `.github/workflows/ci.yml` roda a cada `push`: faz checkout, configura o Python 3.12, instala `fastapi/requirements.txt` e executa `pytest tests/ -v`. Qualquer teste que falhe faz o job terminar com erro.

### Alterações feitas na API (TP3 - parte 3)

| Arquivo | Alteração | Motivo |
|---------|-----------|--------|
| `fastapi/models/prediction.py` | `PredictRequest.text` agora exige `min_length=1` e `max_length=2000` | Antes, texto vazio e texto de 1 MB eram aceitos (201), permitindo gravar payloads arbitrariamente grandes no banco. Agora retornam 422 |

Os demais controles (BOLA, `extra="forbid"`, rate limit, JWT) já funcionavam corretamente e só receberam testes.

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
- `tests/` - Testes pytest (`conftest.py` + um arquivo por aspecto de segurança)
- `.github/workflows/ci.yml` - Pipeline de CI (GitHub Actions)
- `zap/` - Relatório do OWASP ZAP e análise dos findings
- `others/` - DFD
