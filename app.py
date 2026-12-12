"""Aplicação de banco de dados — cadastro de clientes com SQLite.

Aplicação de linha de comando, sem dependências externas (só a biblioteca
padrão do Python 3). Permite cadastrar, listar, buscar, editar e excluir
clientes em um banco SQLite local.

Uso:
    python3 app.py adicionar "Maria Silva" maria@exemplo.com "11 99999-0000"
    python3 app.py listar
    python3 app.py buscar maria
    python3 app.py editar 1 --email novo@exemplo.com
    python3 app.py excluir 1
    python3 app.py menu          # modo interativo
"""

import argparse
import sqlite3
import sys
from pathlib import Path

BANCO_PADRAO = Path(__file__).with_name("clientes.db")


def conectar(caminho=BANCO_PADRAO):
    """Abre a conexão e garante que a tabela exista."""
    conexao = sqlite3.connect(caminho)
    conexao.row_factory = sqlite3.Row
    conexao.execute(
        """
        CREATE TABLE IF NOT EXISTS clientes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            telefone TEXT,
            criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
        )
        """
    )
    conexao.commit()
    return conexao


def adicionar(conexao, nome, email, telefone=None):
    """Cadastra um cliente e devolve o id criado."""
    cursor = conexao.execute(
        "INSERT INTO clientes (nome, email, telefone) VALUES (?, ?, ?)",
        (nome, email, telefone),
    )
    conexao.commit()
    return cursor.lastrowid


def listar(conexao):
    """Devolve todos os clientes, ordenados por nome."""
    return conexao.execute(
        "SELECT id, nome, email, telefone, criado_em FROM clientes ORDER BY nome"
    ).fetchall()


def buscar(conexao, termo):
    """Busca clientes por parte do nome ou do e-mail."""
    padrao = f"%{termo}%"
    return conexao.execute(
        "SELECT id, nome, email, telefone, criado_em FROM clientes "
        "WHERE nome LIKE ? OR email LIKE ? ORDER BY nome",
        (padrao, padrao),
    ).fetchall()


def editar(conexao, cliente_id, nome=None, email=None, telefone=None):
    """Atualiza os campos informados. Devolve True se o cliente existia."""
    campos, valores = [], []
    for coluna, valor in (("nome", nome), ("email", email), ("telefone", telefone)):
        if valor is not None:
            campos.append(f"{coluna} = ?")
            valores.append(valor)
    if not campos:
        return False
    valores.append(cliente_id)
    cursor = conexao.execute(
        f"UPDATE clientes SET {', '.join(campos)} WHERE id = ?", valores
    )
    conexao.commit()
    return cursor.rowcount > 0


def excluir(conexao, cliente_id):
    """Exclui um cliente. Devolve True se ele existia."""
    cursor = conexao.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
    conexao.commit()
    return cursor.rowcount > 0


def mostrar(clientes):
    if not clientes:
        print("Nenhum cliente encontrado.")
        return
    for c in clientes:
        telefone = c["telefone"] or "-"
        print(f"#{c['id']}  {c['nome']}  <{c['email']}>  tel: {telefone}")


def menu(conexao):
    """Modo interativo simples."""
    while True:
        print("\n1) Adicionar  2) Listar  3) Buscar  4) Editar  5) Excluir  0) Sair")
        opcao = input("Escolha: ").strip()
        try:
            if opcao == "1":
                nome = input("Nome: ").strip()
                email = input("E-mail: ").strip()
                telefone = input("Telefone (opcional): ").strip() or None
                print(f"Cliente cadastrado com id {adicionar(conexao, nome, email, telefone)}.")
            elif opcao == "2":
                mostrar(listar(conexao))
            elif opcao == "3":
                mostrar(buscar(conexao, input("Buscar por: ").strip()))
            elif opcao == "4":
                cliente_id = int(input("Id do cliente: "))
                nome = input("Novo nome (Enter mantém): ").strip() or None
                email = input("Novo e-mail (Enter mantém): ").strip() or None
                telefone = input("Novo telefone (Enter mantém): ").strip() or None
                print("Atualizado." if editar(conexao, cliente_id, nome, email, telefone)
                      else "Cliente não encontrado ou nada para alterar.")
            elif opcao == "5":
                cliente_id = int(input("Id do cliente: "))
                print("Excluído." if excluir(conexao, cliente_id) else "Cliente não encontrado.")
            elif opcao == "0":
                return
            else:
                print("Opção inválida.")
        except sqlite3.IntegrityError:
            print("Erro: já existe um cliente com esse e-mail.")
        except ValueError:
            print("Erro: id deve ser um número.")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Cadastro de clientes (SQLite)")
    parser.add_argument("--banco", default=str(BANCO_PADRAO), help="arquivo do banco")
    sub = parser.add_subparsers(dest="comando")

    p = sub.add_parser("adicionar", help="cadastra um cliente")
    p.add_argument("nome")
    p.add_argument("email")
    p.add_argument("telefone", nargs="?")

    sub.add_parser("listar", help="lista todos os clientes")

    p = sub.add_parser("buscar", help="busca por nome ou e-mail")
    p.add_argument("termo")

    p = sub.add_parser("editar", help="edita um cliente")
    p.add_argument("id", type=int)
    p.add_argument("--nome")
    p.add_argument("--email")
    p.add_argument("--telefone")

    p = sub.add_parser("excluir", help="exclui um cliente")
    p.add_argument("id", type=int)

    sub.add_parser("menu", help="modo interativo")

    args = parser.parse_args(argv)
    conexao = conectar(args.banco)
    try:
        if args.comando == "adicionar":
            novo_id = adicionar(conexao, args.nome, args.email, args.telefone)
            print(f"Cliente cadastrado com id {novo_id}.")
        elif args.comando == "listar":
            mostrar(listar(conexao))
        elif args.comando == "buscar":
            mostrar(buscar(conexao, args.termo))
        elif args.comando == "editar":
            ok = editar(conexao, args.id, args.nome, args.email, args.telefone)
            print("Atualizado." if ok else "Cliente não encontrado ou nada para alterar.")
            return 0 if ok else 1
        elif args.comando == "excluir":
            ok = excluir(conexao, args.id)
            print("Excluído." if ok else "Cliente não encontrado.")
            return 0 if ok else 1
        else:  # menu ou nenhum comando
            menu(conexao)
    except sqlite3.IntegrityError:
        print("Erro: já existe um cliente com esse e-mail.", file=sys.stderr)
        return 1
    finally:
        conexao.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
