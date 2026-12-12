"""Testes da aplicação de banco de dados. Rode com: python3 -m unittest -v"""

import sqlite3
import unittest

import app


class TestClientes(unittest.TestCase):
    def setUp(self):
        self.conexao = app.conectar(":memory:")

    def tearDown(self):
        self.conexao.close()

    def test_adicionar_e_listar(self):
        app.adicionar(self.conexao, "Maria Silva", "maria@exemplo.com", "11 99999-0000")
        app.adicionar(self.conexao, "João Souza", "joao@exemplo.com")
        clientes = app.listar(self.conexao)
        self.assertEqual([c["nome"] for c in clientes], ["João Souza", "Maria Silva"])

    def test_email_duplicado_falha(self):
        app.adicionar(self.conexao, "Maria", "maria@exemplo.com")
        with self.assertRaises(sqlite3.IntegrityError):
            app.adicionar(self.conexao, "Outra Maria", "maria@exemplo.com")

    def test_buscar(self):
        app.adicionar(self.conexao, "Maria Silva", "maria@exemplo.com")
        app.adicionar(self.conexao, "João Souza", "joao@exemplo.com")
        self.assertEqual(len(app.buscar(self.conexao, "maria")), 1)
        self.assertEqual(len(app.buscar(self.conexao, "exemplo.com")), 2)
        self.assertEqual(len(app.buscar(self.conexao, "ninguem")), 0)

    def test_editar(self):
        cliente_id = app.adicionar(self.conexao, "Maria", "maria@exemplo.com")
        self.assertTrue(app.editar(self.conexao, cliente_id, email="nova@exemplo.com"))
        self.assertEqual(app.listar(self.conexao)[0]["email"], "nova@exemplo.com")
        self.assertFalse(app.editar(self.conexao, 999, nome="Fantasma"))

    def test_excluir(self):
        cliente_id = app.adicionar(self.conexao, "Maria", "maria@exemplo.com")
        self.assertTrue(app.excluir(self.conexao, cliente_id))
        self.assertEqual(app.listar(self.conexao), [])
        self.assertFalse(app.excluir(self.conexao, cliente_id))


if __name__ == "__main__":
    unittest.main()
