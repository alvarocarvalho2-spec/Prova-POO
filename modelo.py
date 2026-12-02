"""Regras de negócio do sistema de loja. Este módulo não depende de Tkinter."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, datetime
import math
from typing import Iterable


def _dinheiro(valor: float) -> float:
    """Normaliza um valor monetário para centavos."""
    return round(float(valor) + 1e-10, 2)


def _quantidade_inteira(valor: int, campo: str) -> int:
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(f"{campo} deve ser um número inteiro.")
    return valor


class Produto(ABC):
    """Produto-base com preço e estoque encapsulados."""

    def __init__(self, codigo: str, nome: str, preco: float, estoque: int) -> None:
        codigo = str(codigo).strip()
        nome = str(nome).strip()
        if not codigo:
            raise ValueError("O código do produto é obrigatório.")
        if not nome:
            raise ValueError("O nome do produto é obrigatório.")
        self.codigo = codigo
        self.nome = nome
        self.__preco = 0.0
        self.__estoque = 0
        self.preco = preco
        self.estoque = estoque

    @property
    def preco(self) -> float:
        return self.__preco

    @preco.setter
    def preco(self, valor: float) -> None:
        try:
            numero = float(valor)
        except (TypeError, ValueError) as exc:
            raise ValueError("O preço deve ser numérico.") from exc
        if not math.isfinite(numero) or numero <= 0:
            raise ValueError("O preço deve ser maior que zero.")
        self.__preco = _dinheiro(numero)

    @property
    def estoque(self) -> int:
        return self.__estoque

    @estoque.setter
    def estoque(self, valor: int) -> None:
        quantidade = _quantidade_inteira(valor, "O estoque")
        if quantidade < 0:
            raise ValueError("O estoque não pode ser negativo.")
        self.__estoque = quantidade

    @abstractmethod
    def preco_final(self) -> float:
        """Retorna o preço unitário final segundo a categoria."""

    @property
    def categoria(self) -> str:
        return type(self).__name__

    def validar_venda(self) -> None:
        """Hook polimórfico para regras de venda específicas da categoria."""

    def permitido_no_catalogo(self) -> bool:
        """Categorias especiais podem ocultar itens que não podem ser vendidos."""
        return True

    def __str__(self) -> str:
        return f"{self.nome} ({self.codigo})"


class Eletronico(Produto):
    def __init__(self, codigo: str, nome: str, preco: float, estoque: int,
                 garantia_meses: int) -> None:
        super().__init__(codigo, nome, preco, estoque)
        self.garantia_meses = garantia_meses

    @property
    def garantia_meses(self) -> int:
        return self._garantia_meses

    @garantia_meses.setter
    def garantia_meses(self, valor: int) -> None:
        quantidade = _quantidade_inteira(valor, "A garantia")
        if quantidade < 0:
            raise ValueError("A garantia não pode ser negativa.")
        self._garantia_meses = quantidade

    def preco_final(self) -> float:
        return _dinheiro(self.preco * 1.10)


class Alimento(Produto):
    def __init__(self, codigo: str, nome: str, preco: float, estoque: int,
                 validade: date | datetime) -> None:
        super().__init__(codigo, nome, preco, estoque)
        self.validade = validade

    @property
    def validade(self) -> date:
        return self._validade

    @validade.setter
    def validade(self, valor: date | datetime) -> None:
        if isinstance(valor, datetime):
            valor = valor.date()
        if not isinstance(valor, date):
            raise ValueError("A validade deve ser uma data válida.")
        self._validade = valor

    @property
    def vencido(self) -> bool:
        return self.validade < date.today()

    def verificar_validade(self) -> None:
        if self.vencido:
            raise ValueError(f"O alimento '{self.nome}' está vencido e não pode ser vendido.")

    def validar_venda(self) -> None:
        self.verificar_validade()

    def permitido_no_catalogo(self) -> bool:
        return not self.vencido

    def preco_final(self) -> float:
        return _dinheiro(self.preco * 0.95)


class Roupa(Produto):
    TAMANHOS = ("P", "M", "G", "GG")

    def __init__(self, codigo: str, nome: str, preco: float, estoque: int,
                 tamanho: str) -> None:
        super().__init__(codigo, nome, preco, estoque)
        self.tamanho = tamanho

    @property
    def tamanho(self) -> str:
        return self._tamanho

    @tamanho.setter
    def tamanho(self, valor: str) -> None:
        tamanho = str(valor).strip().upper()
        if tamanho not in self.TAMANHOS:
            raise ValueError("O tamanho deve ser P, M, G ou GG.")
        self._tamanho = tamanho

    def preco_final(self) -> float:
        return _dinheiro(self.preco * (1.08 if self.tamanho == "GG" else 1.0))


class Pagamento(ABC):
    @abstractmethod
    def calcular(self, valor: float) -> float:
        """Calcula o total devido após as regras da forma de pagamento."""

    @property
    def descricao(self) -> str:
        return type(self).__name__


class Pix(Pagamento):
    def calcular(self, valor: float) -> float:
        return _dinheiro(float(valor) * 0.95)


class Cartao(Pagamento):
    def __init__(self, parcelas: int = 1) -> None:
        self.parcelas = parcelas

    @property
    def parcelas(self) -> int:
        return self._parcelas

    @parcelas.setter
    def parcelas(self, valor: int) -> None:
        quantidade = _quantidade_inteira(valor, "A quantidade de parcelas")
        if not 1 <= quantidade <= 6:
            raise ValueError("O cartão permite de 1 a 6 parcelas.")
        self._parcelas = quantidade

    def calcular(self, valor: float) -> float:
        total = float(valor) * (1.03 if self.parcelas >= 4 else 1.0)
        return _dinheiro(total)

    def valor_parcela(self, valor: float) -> float:
        total = self.calcular(valor)
        return _dinheiro(total / self.parcelas)

    @property
    def descricao(self) -> str:
        return f"Cartão ({self.parcelas}x)"


class Boleto(Pagamento):
    TAXA = 2.50

    def calcular(self, valor: float) -> float:
        return _dinheiro(float(valor) + self.TAXA)


class ItemCarrinho:
    """Composição do carrinho e da venda: referência ao produto e quantidade."""

    def __init__(self, produto: Produto, quantidade: int) -> None:
        if not isinstance(produto, Produto):
            raise ValueError("O item precisa conter um produto válido.")
        self.produto = produto
        self.quantidade = quantidade

    @property
    def quantidade(self) -> int:
        return self._quantidade

    @quantidade.setter
    def quantidade(self, valor: int) -> None:
        quantidade = _quantidade_inteira(valor, "A quantidade")
        if quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero.")
        self._quantidade = quantidade

    @property
    def preco_unitario(self) -> float:
        return self.produto.preco_final()

    @property
    def subtotal(self) -> float:
        return _dinheiro(self.preco_unitario * self.quantidade)


class Carrinho:
    def __init__(self) -> None:
        self._itens: list[ItemCarrinho] = []

    @property
    def itens(self) -> tuple[ItemCarrinho, ...]:
        return tuple(self._itens)

    def _validar_venda(self, produto: Produto) -> None:
        produto.validar_venda()

    def adicionar(self, produto: Produto, quantidade: int = 1) -> ItemCarrinho:
        quantidade = _quantidade_inteira(quantidade, "A quantidade")
        if quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero.")
        self._validar_venda(produto)
        atual = next((item for item in self._itens if item.produto.codigo == produto.codigo), None)
        total = quantidade + (atual.quantidade if atual else 0)
        if total > produto.estoque:
            raise ValueError("A quantidade solicitada ultrapassa o estoque disponível.")
        if atual:
            atual.quantidade = total
            return atual
        item = ItemCarrinho(produto, quantidade)
        self._itens.append(item)
        return item

    def remover(self, codigo: str) -> None:
        for indice, item in enumerate(self._itens):
            if item.produto.codigo == codigo:
                del self._itens[indice]
                return
        raise ValueError("O produto não está no carrinho.")

    def alterar_quantidade(self, codigo: str, quantidade: int) -> None:
        quantidade = _quantidade_inteira(quantidade, "A quantidade")
        if quantidade <= 0:
            raise ValueError("A quantidade deve ser maior que zero.")
        for item in self._itens:
            if item.produto.codigo == codigo:
                self._validar_venda(item.produto)
                if quantidade > item.produto.estoque:
                    raise ValueError("A quantidade solicitada ultrapassa o estoque disponível.")
                item.quantidade = quantidade
                return
        raise ValueError("O produto não está no carrinho.")

    @property
    def subtotal(self) -> float:
        total = 0.0
        for item in self._itens:
            total += item.produto.preco_final() * item.quantidade
        return _dinheiro(total)

    @property
    def total(self) -> float:
        return self.subtotal

    def limpar(self) -> None:
        self._itens.clear()


class Venda:
    _proximo_codigo = 1

    def __init__(self, itens: Iterable[ItemCarrinho], cliente: str) -> None:
        copia = [ItemCarrinho(item.produto, item.quantidade) for item in itens]
        if not copia:
            raise ValueError("Não é possível criar uma venda sem itens.")
        self.codigo = f"V{Venda._proximo_codigo:04d}"
        Venda._proximo_codigo += 1
        self._itens = copia
        self.cliente = cliente
        self.forma_pagamento: Pagamento | None = None
        self.total_produtos = _dinheiro(sum(item.subtotal for item in copia))
        self.total: float | None = None
        self.data_venda: datetime | None = None
        self.concluida = False

    @property
    def itens(self) -> tuple[ItemCarrinho, ...]:
        return tuple(self._itens)

    def finalizar(self, pagamento: Pagamento) -> float:
        if self.concluida:
            raise ValueError("Esta venda já foi finalizada.")
        if not isinstance(pagamento, Pagamento):
            raise ValueError("A forma de pagamento é inválida.")

        # Validar tudo antes de alterar estoque evita baixas parciais.
        por_codigo: dict[str, tuple[Produto, int]] = {}
        for item in self._itens:
            produto, quantidade = por_codigo.get(item.produto.codigo, (item.produto, 0))
            por_codigo[item.produto.codigo] = (produto, quantidade + item.quantidade)
            item.produto.validar_venda()
        for produto, quantidade in por_codigo.values():
            if quantidade > produto.estoque:
                raise ValueError(f"Estoque insuficiente para '{produto.nome}'.")

        total_calculado = pagamento.calcular(self.total_produtos)
        estoques_anteriores = {codigo: produto.estoque
                               for codigo, (produto, _) in por_codigo.items()}
        try:
            for produto, quantidade in por_codigo.values():
                produto.estoque -= quantidade
        except Exception:
            for codigo, (produto, _) in por_codigo.items():
                produto.estoque = estoques_anteriores[codigo]
            raise

        self.forma_pagamento = pagamento
        self.total = total_calculado
        self.data_venda = datetime.now()
        self.concluida = True
        return total_calculado


class Usuario:
    def __init__(self, identificador: str, nome: str, senha: str) -> None:
        identificador = str(identificador).strip()
        nome = str(nome).strip()
        if not identificador or not nome or not senha:
            raise ValueError("Identificador, nome e senha são obrigatórios.")
        self.identificador = identificador
        self.nome = nome
        self.__senha = str(senha)
        self._tentativas_incorretas = 0
        self._bloqueado = False

    def autenticar(self, senha: str) -> bool:
        if self._bloqueado:
            return False
        if str(senha) == self.__senha:
            self._tentativas_incorretas = 0
            return True
        self._tentativas_incorretas += 1
        if self._tentativas_incorretas >= 3:
            self._bloqueado = True
        return False

    @property
    def tentativas_incorretas(self) -> int:
        return self._tentativas_incorretas

    @property
    def bloqueado(self) -> bool:
        return self._bloqueado


class Cliente(Usuario):
    def __init__(self, identificador: str, nome: str, senha: str) -> None:
        super().__init__(identificador, nome, senha)
        self.carrinho = Carrinho()


class Administrador(Usuario):
    def __init__(self, identificador: str, nome: str, senha: str) -> None:
        super().__init__(identificador, nome, senha)


class Loja:
    """Fachada central: dados em memória, login, autorização e operações do sistema."""

    def __init__(self, produtos: Iterable[Produto] | None = None,
                 usuarios: Iterable[Usuario] | None = None) -> None:
        self._produtos = list(produtos or [])
        self._usuarios = list(usuarios or [])
        self._vendas: list[Venda] = []
        self._usuario_atual: Usuario | None = None
        self._tentativas_desconhecidos: dict[str, int] = {}
        codigos = [produto.codigo for produto in self._produtos]
        if len(codigos) != len(set(codigos)):
            raise ValueError("Os códigos dos produtos devem ser únicos.")
        identificadores = [usuario.identificador.casefold() for usuario in self._usuarios]
        if len(identificadores) != len(set(identificadores)):
            raise ValueError("Os identificadores dos usuários devem ser únicos.")

    @property
    def produtos(self) -> tuple[Produto, ...]:
        return tuple(self._produtos)

    @property
    def usuarios(self) -> tuple[Usuario, ...]:
        return tuple(self._usuarios)

    @property
    def vendas(self) -> tuple[Venda, ...]:
        return tuple(self._vendas)

    @property
    def usuario_atual(self) -> Usuario | None:
        return self._usuario_atual

    def autenticar(self, identificador: str, senha: str) -> Usuario | None:
        chave = str(identificador).strip().casefold()
        usuario = next((u for u in self._usuarios if u.identificador.casefold() == chave), None)
        if usuario is None:
            tentativas = self._tentativas_desconhecidos.get(chave, 0)
            if tentativas >= 3:
                return None
            self._tentativas_desconhecidos[chave] = tentativas + 1
            return None
        if usuario.bloqueado:
            return None
        if usuario.autenticar(senha):
            self._usuario_atual = usuario
            return usuario
        return None

    def encerrar_sessao(self) -> None:
        self._usuario_atual = None

    def login_bloqueado(self, identificador: str) -> bool:
        chave = str(identificador).strip().casefold()
        usuario = next((u for u in self._usuarios if u.identificador.casefold() == chave), None)
        if usuario:
            return usuario.bloqueado
        return self._tentativas_desconhecidos.get(chave, 0) >= 3

    def _exigir(self, perfil: type[Usuario]) -> Usuario:
        if self._usuario_atual is None:
            raise PermissionError("Faça login para continuar.")
        if not isinstance(self._usuario_atual, perfil):
            raise PermissionError("Seu perfil não tem acesso a esta operação.")
        return self._usuario_atual

    def listar_produtos_admin(self) -> tuple[Produto, ...]:
        self._exigir(Administrador)
        return self.produtos

    def cadastrar_produto(self, produto: Produto) -> None:
        self._exigir(Administrador)
        if any(p.codigo.casefold() == produto.codigo.casefold() for p in self._produtos):
            raise ValueError("Já existe um produto com esse código.")
        self._produtos.append(produto)

    def buscar_produto(self, codigo: str) -> Produto:
        self._exigir(Usuario)
        for produto in self._produtos:
            if produto.codigo.casefold() == str(codigo).casefold():
                return produto
        raise ValueError("Produto não encontrado.")

    def editar_produto(self, codigo: str, **alteracoes: object) -> Produto:
        self._exigir(Administrador)
        produto = self.buscar_produto(codigo)
        permitidos = {"nome", "preco", "estoque", "garantia_meses", "validade", "tamanho"}
        desconhecidos = set(alteracoes) - permitidos
        if desconhecidos:
            raise ValueError(f"Campos não editáveis: {', '.join(sorted(desconhecidos))}.")
        antigos = {campo: getattr(produto, campo) for campo in alteracoes}
        try:
            for campo, valor in alteracoes.items():
                if campo == "nome":
                    texto = str(valor).strip()
                    if not texto:
                        raise ValueError("O nome do produto é obrigatório.")
                    produto.nome = texto
                else:
                    setattr(produto, campo, valor)
        except Exception:
            for campo, valor in antigos.items():
                setattr(produto, campo, valor)
            raise
        return produto

    def listar_catalogo(self, categoria: str = "Todas", busca: str = "") -> tuple[tuple[Produto, float], ...]:
        self._exigir(Cliente)
        termo = str(busca).strip().casefold()
        resultados: list[tuple[Produto, float]] = []
        # Polimorfismo: cada subclasse calcula seu preço sem seleção por tipo.
        for produto in self._produtos:
            if not produto.permitido_no_catalogo():
                continue
            if categoria not in ("Todas", "Todos", "") and produto.categoria != categoria:
                continue
            if termo and termo not in produto.nome.casefold():
                continue
            resultados.append((produto, produto.preco_final()))
        return tuple(resultados)

    def filtrar_produtos_categoria(self, categoria: str) -> tuple[tuple[Produto, float], ...]:
        return self.listar_catalogo(categoria=categoria)

    def adicionar_ao_carrinho(self, codigo: str, quantidade: int = 1) -> ItemCarrinho:
        cliente = self._exigir(Cliente)
        produto = self.buscar_produto(codigo)
        return cliente.carrinho.adicionar(produto, quantidade)

    def remover_do_carrinho(self, codigo: str) -> None:
        cliente = self._exigir(Cliente)
        cliente.carrinho.remover(codigo)

    def alterar_quantidade_carrinho(self, codigo: str, quantidade: int) -> None:
        cliente = self._exigir(Cliente)
        cliente.carrinho.alterar_quantidade(codigo, quantidade)

    def finalizar_compra(self, pagamento: Pagamento) -> Venda:
        cliente = self._exigir(Cliente)
        venda = Venda(cliente.carrinho.itens, cliente.identificador)
        venda.finalizar(pagamento)
        self._vendas.append(venda)
        cliente.carrinho.limpar()
        return venda

    def historico_vendas(self) -> tuple[Venda, ...]:
        self._exigir(Administrador)
        return self.vendas

    def total_vendido(self) -> float:
        self._exigir(Administrador)
        return _dinheiro(sum(venda.total or 0 for venda in self._vendas))

    def resumo_vendas(self) -> dict[str, int | float]:
        vendas = self.historico_vendas()
        return {
            "quantidade_vendas": len(vendas),
            "total_vendido": self.total_vendido(),
            "quantidade_produtos": sum(item.quantidade for venda in vendas for item in venda.itens),
        }