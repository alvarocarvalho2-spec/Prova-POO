"""Testes automatizados do modelo; não abrem janelas nem dependem de Tkinter."""

import unittest
from datetime import date, timedelta

from modelo import (
    Alimento, Administrador, Boleto, Cartao, Carrinho, Cliente,
    Eletronico, Loja, Pix, Produto, Roupa, Venda,
)


class TesteModeloLoja(unittest.TestCase):
    def setUp(self):
        self.fone = Eletronico("E01", "Fone", 100, 10, 12)
        self.arroz = Alimento("A01", "Arroz", 30, 20, date.today() + timedelta(days=120))
        self.camiseta = Roupa("R01", "Camiseta", 50, 15, "M")
        self.moletom = Roupa("R02", "Moletom", 100, 5, "GG")
        self.vencido = Alimento("A99", "Produto vencido", 5, 4, date.today() - timedelta(days=1))
        self.cliente = Cliente("cliente", "Ana Cliente", "cliente123")
        self.cliente2 = Cliente("cliente2", "Bia Cliente", "cliente456")
        self.admin = Administrador("admin", "Caio Admin", "admin123")
        self.admin2 = Administrador("admin2", "Dani Admin", "admin456")
        self.loja = Loja(
            [self.fone, self.arroz, self.camiseta, self.moletom, self.vencido],
            [self.cliente, self.cliente2, self.admin, self.admin2],
        )

    def login_cliente(self):
        self.assertIs(self.loja.autenticar("cliente", "cliente123"), self.cliente)

    def login_admin(self):
        self.assertIs(self.loja.autenticar("admin", "admin123"), self.admin)

    def test_tres_categorias_e_calculo_polimorfico(self):
        self.assertIsInstance(self.fone, Produto)
        self.assertIsInstance(self.arroz, Produto)
        self.assertIsInstance(self.camiseta, Produto)
        resultados = [p.preco_final() for p in (self.fone, self.arroz, self.camiseta, self.moletom)]
        self.assertEqual(resultados, [110.0, 28.5, 50.0, 108.0])

    def test_validacao_de_preco_estoque_tamanho_e_garantia(self):
        with self.assertRaises(ValueError):
            self.fone.preco = 0
        with self.assertRaises(ValueError):
            self.fone.preco = -1
        with self.assertRaises(ValueError):
            self.fone.preco = float("nan")
        with self.assertRaises(ValueError):
            self.fone.preco = float("inf")
        with self.assertRaises(ValueError):
            self.fone.estoque = -1
        with self.assertRaises(ValueError):
            Roupa("R03", "Chapéu", 20, 1, "XG")
        with self.assertRaises(ValueError):
            Eletronico("E02", "Rádio", 20, 1, -2)

    def test_validade_e_impedimento_de_venda_de_alimento_vencido(self):
        self.assertTrue(self.vencido.vencido)
        self.assertFalse(self.arroz.vencido)
        carrinho = Carrinho()
        with self.assertRaisesRegex(ValueError, "vencido"):
            carrinho.adicionar(self.vencido)
        self.login_cliente()
        self.assertNotIn(self.vencido, [produto for produto, _ in self.loja.listar_catalogo()])
        with self.assertRaisesRegex(ValueError, "vencido"):
            self.loja.adicionar_ao_carrinho("A99")

    def test_pagamentos_pix_cartao_e_boleto(self):
        self.assertEqual(Pix().calcular(100), 95.0)
        cartao_sem_juros = Cartao(3)
        self.assertEqual(cartao_sem_juros.calcular(100), 100.0)
        self.assertAlmostEqual(cartao_sem_juros.valor_parcela(100), 100 / 3, places=2)
        cartao_com_juros = Cartao(4)
        self.assertEqual(cartao_com_juros.calcular(100), 103.0)
        self.assertEqual(cartao_com_juros.valor_parcela(100), 25.75)
        with self.assertRaises(ValueError):
            Cartao(0)
        with self.assertRaises(ValueError):
            Cartao(7)
        with self.assertRaises(ValueError):
            Cartao(2.5)
        self.assertEqual(Boleto().calcular(100), 102.5)

    def test_carrinho_adiciona_altera_remove_e_calcula(self):
        carrinho = Carrinho()
        carrinho.adicionar(self.fone, 2)
        carrinho.adicionar(self.arroz, 1)
        self.assertEqual(carrinho.subtotal, 248.5)
        carrinho.alterar_quantidade("E01", 1)
        self.assertEqual(carrinho.total, 138.5)
        carrinho.remover("A01")
        self.assertEqual(len(carrinho.itens), 1)
        with self.assertRaises(ValueError):
            carrinho.remover("inexistente")
        with self.assertRaises(ValueError):
            carrinho.alterar_quantidade("E01", 0)

    def test_limite_de_estoque_considera_itens_ja_adicionados(self):
        carrinho = Carrinho()
        carrinho.adicionar(self.fone, 8)
        with self.assertRaisesRegex(ValueError, "estoque"):
            carrinho.adicionar(self.fone, 3)
        with self.assertRaisesRegex(ValueError, "estoque"):
            carrinho.alterar_quantidade("E01", 11)
        with self.assertRaises(ValueError):
            carrinho.adicionar(self.fone, -1)

    def test_finalizacao_atualiza_estoque_registra_historico_e_total(self):
        self.login_cliente()
        self.loja.adicionar_ao_carrinho("E01", 2)
        self.loja.adicionar_ao_carrinho("A01", 1)
        venda = self.loja.finalizar_compra(Pix())
        self.assertTrue(venda.concluida)
        self.assertEqual(venda.total_produtos, 248.5)
        self.assertEqual(venda.total, 236.08)
        self.assertEqual(venda.forma_pagamento.descricao, "Pix")
        self.assertEqual(self.fone.estoque, 8)
        self.assertEqual(self.arroz.estoque, 19)
        self.assertEqual(len(self.cliente.carrinho.itens), 0)
        self.assertEqual(len(self.loja.vendas), 1)
        self.assertIsNotNone(venda.data_venda)
        with self.assertRaises(PermissionError):
            self.loja.historico_vendas()
        self.login_admin()
        self.assertEqual(len(self.loja.historico_vendas()), 1)
        self.assertEqual(self.loja.total_vendido(), 236.08)
        self.assertEqual(self.loja.resumo_vendas()["quantidade_produtos"], 3)

    def test_erro_na_finalizacao_nao_faz_baixa_parcial_nem_registro(self):
        self.login_cliente()
        self.loja.adicionar_ao_carrinho("E01", 1)
        self.loja.adicionar_ao_carrinho("R02", 5)
        self.moletom.estoque = 2  # Estoque pode mudar depois da inclusão no carrinho.
        with self.assertRaisesRegex(ValueError, "Estoque insuficiente"):
            self.loja.finalizar_compra(Boleto())
        self.assertEqual(self.fone.estoque, 10)
        self.assertEqual(self.moletom.estoque, 2)
        self.assertEqual(len(self.loja.vendas), 0)
        self.assertEqual(len(self.cliente.carrinho.itens), 2)

    def test_hierarquia_de_perfis_e_protecao_das_operacoes(self):
        self.login_cliente()
        with self.assertRaises(PermissionError):
            self.loja.cadastrar_produto(Eletronico("E02", "Teclado", 50, 2, 12))
        with self.assertRaises(PermissionError):
            self.loja.historico_vendas()
        self.loja.encerrar_sessao()
        self.login_admin()
        self.loja.cadastrar_produto(Eletronico("E02", "Teclado", 50, 2, 12))
        editado = self.loja.editar_produto("E02", preco=60, garantia_meses=24)
        self.assertEqual(editado.preco, 60)
        self.assertEqual(editado.garantia_meses, 24)
        with self.assertRaises(ValueError):
            self.loja.editar_produto("E02", preco=-10, estoque=-2)
        self.assertEqual(editado.preco, 60)  # Edição com erro foi revertida.
        self.assertEqual(editado.estoque, 2)

    def test_login_com_sucesso_e_bloqueio_apos_tres_erros(self):
        self.assertIsNone(self.loja.autenticar("cliente", "errada"))
        self.assertIsNone(self.loja.autenticar("cliente", "errada"))
        self.assertFalse(self.loja.login_bloqueado("cliente"))
        self.assertIsNone(self.loja.autenticar("cliente", "errada"))
        self.assertTrue(self.loja.login_bloqueado("cliente"))
        self.assertIsNone(self.loja.autenticar("cliente", "cliente123"))
        self.assertIs(self.loja.autenticar("admin", "admin123"), self.admin)

    def test_usuario_inexistente_tambem_tem_limite_de_tentativas(self):
        for _ in range(3):
            self.assertIsNone(self.loja.autenticar("fantasma", "senha"))
        self.assertTrue(self.loja.login_bloqueado("fantasma"))


if __name__ == "__main__":
    unittest.main(verbosity=2)