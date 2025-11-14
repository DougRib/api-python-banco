# Async Banking API

API RESTful criada com FastAPI para gerenciar contas correntes com operações de depósito, saque e extrato, protegida por autenticação JWT.

## Requisitos

- Python 3.11+
- Virtualenv recomendado

## Instalação

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
.venv\Scripts\activate    # Windows PowerShell
pip install -r requirements.txt
```

Crie um arquivo `.env` para sobrescrever configurações padrão, se desejar:

```
DATABASE_URL=sqlite+aiosqlite:///./bank.db
JWT_SECRET_KEY=sua-chave-super-secreta
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

## Execução

```bash
uvicorn app.main:app --reload
```

A API ficará disponível em `http://127.0.0.1:8000`. A documentação interativa pode ser acessada via `/docs` (Swagger) ou `/redoc`.

## Fluxo básico

1. **Registro** (`POST /auth/register`)
   ```json
   {
     "email": "cliente@bank.com",
     "full_name": "Cliente Banco",
     "password": "senhaFort3"
   }
   ```
2. **Login** (`POST /auth/login`) – retorna o token JWT.
3. Use o token (`Authorization: Bearer <token>`) para acessar os endpoints protegidos:
   - `POST /transactions/deposit`
   - `POST /transactions/withdraw`
   - `GET /transactions/statement`

### Exemplo de depósito
```json
{
  "amount": 150.75,
  "description": "Depósito inicial"
}
```

### Exemplo de saque
```json
{
  "amount": 50,
  "description": "Saque ATM"
}
```

### Extrato
`GET /transactions/statement?limit=20&start_date=2024-01-01T00:00:00`

Retorna o saldo atual da conta e a lista de transações (mais recentes primeiro).

## Estrutura do projeto

```
app/
├── auth.py
├── config.py
├── database.py
├── main.py
├── models.py
├── routers/
│   ├── __init__.py
│   ├── auth.py
│   └── transactions.py
└── schemas.py
```

## Próximos passos sugeridos

- Adicionar testes automatizados (pytest + httpx AsyncClient).
- Implementar índices/lock otimista para cenários de alta concorrência em bancos relacionais.
- Criar migrações com Alembic para ambientes reais.
