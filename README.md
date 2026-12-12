# Aplicação de Banco de Dados

Cadastro de clientes em Python com SQLite — sem instalar nada além do
Python 3 (só biblioteca padrão).

## Como usar

```bash
# Cadastrar
python3 app.py adicionar "Maria Silva" maria@exemplo.com "11 99999-0000"

# Listar todos
python3 app.py listar

# Buscar por nome ou e-mail
python3 app.py buscar maria

# Editar (só os campos que quiser mudar)
python3 app.py editar 1 --email novo@exemplo.com

# Excluir
python3 app.py excluir 1

# Modo interativo (menu)
python3 app.py menu
```

Os dados ficam no arquivo `clientes.db`, criado automaticamente na
primeira execução. Para usar outro arquivo: `python3 app.py --banco outro.db listar`.

## Estrutura

- `app.py` — aplicação (funções de CRUD + interface de linha de comando)
- `test_app.py` — testes automatizados

## Testes

```bash
python3 -m unittest -v
```
