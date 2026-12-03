"""Interface gráfica da loja usando CustomTkinter. O modelo permanece independente da interface."""
from __future__ import annotations

from datetime import date
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk

from modelo import Administrador, Alimento, Boleto, Cartao, Cliente, Eletronico, Pix, Produto, Roupa

# Identidade visual: rosa blush, rosa principal e ameixa para contraste.
ROSA = "#D85B91"
ROSA_ESCURO = "#B83F78"
ROSA_CLARO = "#FCE8F0"
ROSA_PALE = "#FFF5F8"
FUNDO = "#FFF9FB"
BRANCO = "#FFFFFF"
TEXTO = "#382632"
SECUNDARIO = "#8D7582"
BORDA = "#F0DCE5"
VERDE = "#32866A"
VERMELHO = "#C94D64"

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


def moeda(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


class App(ctk.CTk):
    """Janela principal: mantém a Loja e gerencia a navegação entre telas."""
    def __init__(self, sistema):
        super().__init__()
        self.loja = sistema
        self.usuario = None
        self.tela_atual = None
        self.title("Vitrine Rosa | Loja de Produtos")
        self.geometry("1280x820")
        self.minsize(980, 680)
        self.configure(fg_color=FUNDO)
        self.mostrar(TelaLogin)

    def mostrar(self, classe_tela):
        if self.tela_atual is not None:
            self.tela_atual.destroy()
        self.tela_atual = classe_tela(self)
        self.tela_atual.pack(fill="both", expand=True)

    def abrir_inicio_perfil(self):
        self.usuario = self.loja.usuario_atual
        if isinstance(self.usuario, Cliente):
            self.mostrar(TelaCatalogo)
        elif isinstance(self.usuario, Administrador):
            self.mostrar(TelaProdutos)

    def sair(self):
        self.loja.encerrar_sessao()
        self.usuario = None
        self.mostrar(TelaLogin)


class TelaBase(ctk.CTkFrame):
    titulo = "Vitrine Rosa"
    def __init__(self, master: App):
        super().__init__(master, fg_color=FUNDO, corner_radius=0)
        self.app = master
        self.loja = master.loja
        self._montar_topo()
        self.conteudo = ctk.CTkFrame(self, fg_color="transparent")
        self.conteudo.pack(fill="both", expand=True, padx=34, pady=(24, 30))

    def _montar_topo(self):
        topo = ctk.CTkFrame(self, fg_color=BRANCO, corner_radius=0, height=76,
                            border_width=1, border_color=BORDA)
        topo.pack(fill="x")
        topo.pack_propagate(False)
        marca = ctk.CTkFrame(topo, fg_color="transparent")
        marca.pack(side="left", padx=30)
        ctk.CTkLabel(marca, text="♡ VITRINE ROSA", text_color=ROSA_ESCURO,
                     font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(marca, text="SUA LOJA, DO SEU JEITO", text_color=SECUNDARIO,
                     font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w")
        nav = ctk.CTkFrame(topo, fg_color="transparent")
        nav.pack(side="right", padx=22)
        if isinstance(self.loja.usuario_atual, Cliente):
            self._nav_btn(nav, "Catálogo", lambda: self.app.mostrar(TelaCatalogo))
            self._nav_btn(nav, "Meu carrinho", lambda: self.app.mostrar(TelaCarrinho))
        elif isinstance(self.loja.usuario_atual, Administrador):
            self._nav_btn(nav, "Produtos", lambda: self.app.mostrar(TelaProdutos))
            self._nav_btn(nav, "Vendas", lambda: self.app.mostrar(TelaHistorico))
        nome = self.loja.usuario_atual.nome if self.loja.usuario_atual else ""
        ctk.CTkLabel(nav, text=nome, text_color=SECUNDARIO,
                     font=ctk.CTkFont(size=11, weight="bold")).pack(side="left", padx=12)
        self._nav_btn(nav, "Sair", self.app.sair, secundario=True)

    @staticmethod
    def _nav_btn(pai, texto, comando, secundario=False):
        ctk.CTkButton(pai, text=texto, command=comando, width=104, height=36,
                      corner_radius=11, fg_color=ROSA_CLARO if secundario else ROSA,
                      hover_color="#F7D4E2" if secundario else ROSA_ESCURO,
                      text_color=ROSA_ESCURO if secundario else BRANCO,
                      font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=4)

    def titulo_secao(self, titulo, subtitulo):
        ctk.CTkLabel(self.conteudo, text=titulo, text_color=TEXTO,
                     font=ctk.CTkFont(size=27, weight="bold")).pack(anchor="w")
        ctk.CTkLabel(self.conteudo, text=subtitulo, text_color=SECUNDARIO,
                     font=ctk.CTkFont(size=12)).pack(anchor="w", pady=(3, 18))

    def erro(self, exc, titulo="Não foi possível concluir"):
        messagebox.showerror(titulo, str(exc), parent=self)

    def sucesso(self, texto, titulo="Tudo certo!"):
        messagebox.showinfo(titulo, texto, parent=self)


class TelaLogin(ctk.CTkFrame):
    def __init__(self, master: App):
        super().__init__(master, fg_color=FUNDO, corner_radius=0)
        self.app, self.loja = master, master.loja
        lateral = ctk.CTkFrame(self, fg_color=ROSA, corner_radius=0, width=420)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        ctk.CTkLabel(lateral, text="♡", text_color=BRANCO,
                     font=ctk.CTkFont(size=78, weight="bold")).pack(anchor="w", padx=55, pady=(120, 0))
        ctk.CTkLabel(lateral, text="VITRINE\nROSA", text_color=BRANCO, justify="left",
                     font=ctk.CTkFont(size=39, weight="bold")).pack(anchor="w", padx=58, pady=(0, 12))
        ctk.CTkLabel(lateral, text="Um jeito mais leve de\nencontrar o que combina\ncom você.",
                     text_color="#FFF0F5", justify="left",
                     font=ctk.CTkFont(size=17)).pack(anchor="w", padx=60)
        ctk.CTkLabel(lateral, text="CATÁLOGO  ·  CARRINHO  ·  EXPERIÊNCIA",
                     text_color="#FFE0EB", font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w", padx=60, pady=(50, 0))
        area = ctk.CTkFrame(self, fg_color="transparent")
        area.pack(side="left", fill="both", expand=True)
        card = ctk.CTkFrame(area, fg_color=BRANCO, corner_radius=24,
                            border_width=1, border_color=BORDA, width=450, height=520)
        card.place(relx=.5, rely=.5, anchor="center")
        card.pack_propagate(False)
        ctk.CTkLabel(card, text="Boas-vindas!", text_color=TEXTO,
                     font=ctk.CTkFont(size=28, weight="bold")).pack(anchor="w", padx=38, pady=(38, 4))
        ctk.CTkLabel(card, text="Entre na sua conta para continuar.", text_color=SECUNDARIO,
                     font=ctk.CTkFont(size=12)).pack(anchor="w", padx=40, pady=(0, 28))
        ctk.CTkLabel(card, text="USUÁRIO", text_color=SECUNDARIO,
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=40)
        self.usuario = ctk.CTkEntry(card, height=44, placeholder_text="Digite seu usuário",
                                    corner_radius=11, border_color=BORDA)
        self.usuario.pack(fill="x", padx=38, pady=(6, 16))
        ctk.CTkLabel(card, text="SENHA", text_color=SECUNDARIO,
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=40)
        self.senha = ctk.CTkEntry(card, height=44, placeholder_text="Digite sua senha", show="•",
                                  corner_radius=11, border_color=BORDA)
        self.senha.pack(fill="x", padx=38, pady=(6, 18))
        self.feedback = ctk.CTkLabel(card, text="", text_color=VERMELHO, wraplength=360)
        self.feedback.pack(padx=35, pady=(0, 8))
        ctk.CTkButton(card, text="Entrar na loja  →", command=self.entrar, height=46,
                      corner_radius=12, fg_color=ROSA, hover_color=ROSA_ESCURO,
                      font=ctk.CTkFont(size=13, weight="bold")).pack(fill="x", padx=38)
        ctk.CTkLabel(card, text="CLIENTES  ana / ana123   ·   bruno / bruno123\nADMIN  admin / admin123   ·   gerente / gerente123",
                     text_color=SECUNDARIO, justify="left", font=ctk.CTkFont(size=9)).pack(anchor="w", padx=40, pady=(25, 0))
        self.usuario.focus()
        # O CustomTkinter bloqueia bind_all(); vinculamos o Enter somente à janela principal.
        self.app.bind("<Return>", self._enter)

    def _enter(self, _event=None):
        if self.winfo_exists(): self.entrar()

    def entrar(self):
        identificador = self.usuario.get().strip()
        if self.loja.login_bloqueado(identificador):
            self.feedback.configure(text="Acesso bloqueado após três tentativas incorretas.")
            messagebox.showerror("Acesso bloqueado", "Este usuário atingiu o limite de tentativas.", parent=self)
            return
        usuario = self.loja.autenticar(identificador, self.senha.get())
        if usuario is None:
            mensagem = ("Acesso bloqueado após três tentativas incorretas." if self.loja.login_bloqueado(identificador)
                        else "Usuário ou senha incorretos.")
            self.feedback.configure(text=mensagem)
            if self.loja.login_bloqueado(identificador):
                messagebox.showerror("Acesso bloqueado", mensagem, parent=self)
            return
        self.app.unbind("<Return>")
        self.app.abrir_inicio_perfil()


class TelaCatalogo(TelaBase):
    def __init__(self, master):
        super().__init__(master)
        self.titulo_secao("Encontre seus favoritos", "Explore os produtos disponíveis e escolha o que deseja levar.")
        filtros = ctk.CTkFrame(self.conteudo, fg_color=BRANCO, corner_radius=16,
                               border_width=1, border_color=BORDA)
        filtros.pack(fill="x", pady=(0, 18))
        self.busca = ctk.CTkEntry(filtros, placeholder_text="Buscar produto...", width=260, height=40,
                                  border_color=BORDA, corner_radius=10)
        self.busca.pack(side="left", padx=14, pady=12)
        self.busca.bind("<KeyRelease>", lambda _e: self.atualizar_cards())
        self.categoria = ctk.CTkOptionMenu(filtros, values=["Todas", "Eletronico", "Alimento", "Roupa"],
                                           command=lambda _v: self.atualizar_cards(), fg_color=ROSA,
                                           button_color=ROSA_ESCURO, button_hover_color=ROSA_ESCURO)
        self.categoria.pack(side="left", padx=8)
        ctk.CTkButton(filtros, text="Atualizar", width=100, command=self.atualizar_cards,
                      fg_color=ROSA_CLARO, hover_color="#F7D4E2", text_color=ROSA_ESCURO).pack(side="right", padx=14)
        self.grade = ctk.CTkScrollableFrame(self.conteudo, fg_color="transparent", corner_radius=0)
        self.grade.pack(fill="both", expand=True)
        self.grade.grid_columnconfigure((0, 1, 2), weight=1, uniform="cards")
        self.atualizar_cards()

    def _detalhe(self, p):
        if isinstance(p, Eletronico): return f"Garantia de {p.garantia_meses} meses"
        if isinstance(p, Alimento): return f"Validade: {p.validade.strftime('%d/%m/%Y')}"
        if isinstance(p, Roupa): return f"Tamanho {p.tamanho}"
        return p.categoria

    def atualizar_cards(self):
        for w in self.grade.winfo_children(): w.destroy()
        itens = self.loja.listar_catalogo(self.categoria.get(), self.busca.get().strip())
        if not itens:
            ctk.CTkLabel(self.grade, text="Nenhum produto encontrado.", text_color=SECUNDARIO,
                         font=ctk.CTkFont(size=14)).grid(row=0, column=0, padx=20, pady=35)
            return
        for indice, (produto, preco) in enumerate(itens):
            card = ctk.CTkFrame(self.grade, fg_color=BRANCO, corner_radius=18,
                                border_width=1, border_color=BORDA)
            card.grid(row=indice // 3, column=indice % 3, sticky="nsew", padx=9, pady=9)
            faixa = ctk.CTkFrame(card, fg_color=ROSA_CLARO, corner_radius=13, height=112)
            faixa.pack(fill="x", padx=12, pady=(12, 8)); faixa.pack_propagate(False)
            simbolo = {"Eletronico": "✧", "Alimento": "♡", "Roupa": "✿"}.get(produto.categoria, "♡")
            ctk.CTkLabel(faixa, text=simbolo, text_color=ROSA,
                         font=ctk.CTkFont(size=48, weight="bold")).pack(expand=True)
            ctk.CTkLabel(card, text=produto.categoria.upper(), text_color=ROSA_ESCURO,
                         font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w", padx=17, pady=(4, 2))
            ctk.CTkLabel(card, text=produto.nome, text_color=TEXTO,
                         font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", padx=17)
            ctk.CTkLabel(card, text=self._detalhe(produto), text_color=SECUNDARIO,
                         font=ctk.CTkFont(size=10)).pack(anchor="w", padx=17, pady=(3, 8))
            rodape = ctk.CTkFrame(card, fg_color="transparent")
            rodape.pack(fill="x", padx=15, pady=(2, 14))
            ctk.CTkFrame(rodape, fg_color="transparent").pack(side="left", expand=True)
            ctk.CTkLabel(rodape, text=moeda(preco), text_color=ROSA_ESCURO,
                         font=ctk.CTkFont(size=17, weight="bold")).pack(anchor="w")
            ctk.CTkLabel(rodape, text=f"{produto.estoque} disponíveis", text_color=SECUNDARIO,
                         font=ctk.CTkFont(size=9)).pack(anchor="w")
            ctk.CTkButton(rodape, text="Adicionar +", width=112, height=34, corner_radius=10,
                          fg_color=ROSA, hover_color=ROSA_ESCURO,
                          command=lambda codigo=produto.codigo: self.adicionar(codigo)).pack(side="right", padx=(4, 0))

    def adicionar(self, codigo):
        try:
            self.loja.adicionar_ao_carrinho(codigo)
            self.sucesso("Produto adicionado ao carrinho.")
        except Exception as exc: self.erro(exc)


class TelaProdutos(TelaBase):
    """Área administrativa: gerenciamento em cartões, sem Treeview/tabela."""
    def __init__(self, master):
        super().__init__(master)
        self.codigo_edicao = None
        self.titulo_secao("Gestão de produtos", "Cadastre, edite e acompanhe os itens disponíveis na loja.")
        corpo = ctk.CTkFrame(self.conteudo, fg_color="transparent")
        corpo.pack(fill="both", expand=True)
        corpo.grid_columnconfigure(0, weight=3); corpo.grid_columnconfigure(1, weight=2); corpo.grid_rowconfigure(0, weight=1)
        painel = ctk.CTkFrame(corpo, fg_color=BRANCO, corner_radius=18, border_width=1, border_color=BORDA)
        painel.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        ctk.CTkLabel(painel, text="Produtos cadastrados", text_color=TEXTO,
                     font=ctk.CTkFont(size=17, weight="bold")).pack(anchor="w", padx=18, pady=16)
        self.lista = ctk.CTkScrollableFrame(painel, fg_color="transparent")
        self.lista.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        form = ctk.CTkFrame(corpo, fg_color=BRANCO, corner_radius=18, border_width=1, border_color=BORDA)
        form.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(form, text="Dados do produto", text_color=TEXTO,
                     font=ctk.CTkFont(size=17, weight="bold")).pack(anchor="w", padx=20, pady=(18, 12))
        self.categoria = ctk.CTkOptionMenu(form, values=["Eletronico", "Alimento", "Roupa"], command=self.atualizar_especifico,
                                           fg_color=ROSA, button_color=ROSA_ESCURO)
        self.categoria.pack(fill="x", padx=18, pady=6)
        self.campos = {}
        for chave, dica in [("codigo", "Código"), ("nome", "Nome do produto"), ("preco", "Preço base (ex.: 49.90)"), ("estoque", "Quantidade em estoque")]:
            campo = ctk.CTkEntry(form, placeholder_text=dica, height=39, border_color=BORDA)
            campo.pack(fill="x", padx=18, pady=6); self.campos[chave] = campo
        self.area_especifica = ctk.CTkFrame(form, fg_color="transparent")
        self.area_especifica.pack(fill="x", padx=18, pady=5)
        self.atualizar_especifico(self.categoria.get())
        ctk.CTkButton(form, text="Salvar produto", command=self.salvar, height=42,
                      fg_color=ROSA, hover_color=ROSA_ESCURO).pack(fill="x", padx=18, pady=(16, 7))
        ctk.CTkButton(form, text="Limpar formulário", command=self.limpar, height=38,
                      fg_color=ROSA_CLARO, hover_color="#F7D4E2", text_color=ROSA_ESCURO).pack(fill="x", padx=18, pady=(0, 16))
        self.atualizar_lista()

    def atualizar_especifico(self, categoria):
        for w in self.area_especifica.winfo_children(): w.destroy()
        chave, dica = {"Eletronico": ("garantia", "Garantia (meses)"), "Alimento": ("validade", "Validade (DD/MM/AAAA)"), "Roupa": ("tamanho", "Tamanho: P, M, G ou GG")}[categoria]
        self.campo_extra = ctk.CTkEntry(self.area_especifica, placeholder_text=dica, height=39, border_color=BORDA)
        self.campo_extra.pack(fill="x"); self.chave_extra = chave

    def detalhe(self, p):
        if isinstance(p, Eletronico): return f"Garantia: {p.garantia_meses} meses"
        if isinstance(p, Alimento): return f"Validade: {p.validade.strftime('%d/%m/%Y')}"
        return f"Tamanho: {p.tamanho}"

    def atualizar_lista(self):
        for w in self.lista.winfo_children(): w.destroy()
        for p in self.loja.listar_produtos_admin():
            card = ctk.CTkFrame(self.lista, fg_color=ROSA_PALE, corner_radius=13)
            card.pack(fill="x", padx=5, pady=5)
            info = ctk.CTkFrame(card, fg_color="transparent"); info.pack(side="left", fill="x", expand=True, padx=12, pady=10)
            ctk.CTkLabel(info, text=f"{p.nome}  ·  {p.categoria}", text_color=TEXTO,
                         font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")
            ctk.CTkLabel(info, text=f"Código {p.codigo}  |  {moeda(p.preco_final())}  |  Estoque: {p.estoque}  |  {self.detalhe(p)}",
                         text_color=SECUNDARIO, font=ctk.CTkFont(size=10)).pack(anchor="w", pady=(3, 0))
            ctk.CTkButton(card, text="Editar", width=70, height=30, fg_color=ROSA,
                          hover_color=ROSA_ESCURO, command=lambda produto=p: self.selecionar(produto)).pack(side="right", padx=10)

    def selecionar(self, p):
        self.codigo_edicao = p.codigo
        self.categoria.set(p.categoria)
        self.atualizar_especifico(p.categoria)
        for chave, valor in [("codigo", p.codigo), ("nome", p.nome), ("preco", str(p.preco)), ("estoque", str(p.estoque))]:
            self.campos[chave].delete(0, "end"); self.campos[chave].insert(0, valor)
        extra = p.garantia_meses if isinstance(p, Eletronico) else p.validade.strftime("%d/%m/%Y") if isinstance(p, Alimento) else p.tamanho
        self.campo_extra.insert(0, str(extra))

    def limpar(self):
        self.codigo_edicao = None
        for campo in self.campos.values(): campo.delete(0, "end")
        self.categoria.set("Eletronico"); self.atualizar_especifico("Eletronico")

    def salvar(self):
        try:
            codigo, nome = self.campos["codigo"].get().strip(), self.campos["nome"].get().strip()
            preco, estoque = float(self.campos["preco"].get().replace(",", ".")), int(self.campos["estoque"].get())
            extra = self.campo_extra.get().strip(); categoria = self.categoria.get()
            if self.codigo_edicao:
                alteracoes = {"preco": preco, "estoque": estoque}
                if categoria == "Eletronico": alteracoes["garantia_meses"] = int(extra)
                elif categoria == "Alimento":
                    d, m, a = map(int, extra.split("/")); alteracoes["validade"] = date(a, m, d)
                else: alteracoes["tamanho"] = extra.upper()
                self.loja.editar_produto(self.codigo_edicao, **alteracoes)
                self.sucesso("Produto atualizado com sucesso.")
            else:
                if categoria == "Eletronico": p = Eletronico(codigo, nome, preco, estoque, int(extra))
                elif categoria == "Alimento":
                    d, m, a = map(int, extra.split("/")); p = Alimento(codigo, nome, preco, estoque, date(a, m, d))
                else: p = Roupa(codigo, nome, preco, estoque, extra.upper())
                self.loja.cadastrar_produto(p); self.sucesso("Produto cadastrado com sucesso.")
            self.limpar(); self.atualizar_lista()
        except Exception as exc: self.erro(exc)


class TelaCarrinho(TelaBase):
    def __init__(self, master):
        super().__init__(master)
        self.titulo_secao("Seu carrinho", "Revise os produtos e veja o total atualizado pela forma de pagamento.")
        corpo = ctk.CTkFrame(self.conteudo, fg_color="transparent")
        corpo.pack(fill="both", expand=True)
        corpo.grid_columnconfigure(0, weight=3, uniform="carrinho")
        corpo.grid_columnconfigure(1, weight=2, uniform="carrinho")
        corpo.grid_rowconfigure(0, weight=1)

        painel = ctk.CTkFrame(corpo, fg_color=BRANCO, corner_radius=20, border_width=1, border_color=BORDA)
        painel.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        topo = ctk.CTkFrame(painel, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=(18, 10))
        ctk.CTkLabel(topo, text="Sua sacola", text_color=TEXTO, font=ctk.CTkFont(size=18, weight="bold")).pack(side="left")
        self.itens_titulo = ctk.CTkLabel(topo, text="", text_color=ROSA_ESCURO, font=ctk.CTkFont(size=11, weight="bold"))
        self.itens_titulo.pack(side="right")
        self.lista = ctk.CTkScrollableFrame(painel, fg_color="transparent", corner_radius=12)
        self.lista.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        resumo = ctk.CTkFrame(corpo, fg_color=BRANCO, corner_radius=20, border_width=1, border_color=BORDA)
        resumo.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(resumo, text="Resumo da compra", text_color=TEXTO, font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w", padx=20, pady=(18, 3))
        ctk.CTkLabel(resumo, text="Subtotal dos produtos", text_color=SECUNDARIO, font=ctk.CTkFont(size=11)).pack(anchor="w", padx=20, pady=(0, 4))
        self.subtotal_label = ctk.CTkLabel(resumo, text=moeda(0), text_color=TEXTO, font=ctk.CTkFont(size=17, weight="bold"))
        self.subtotal_label.pack(anchor="w", padx=20, pady=(0, 16))
        ctk.CTkFrame(resumo, height=1, fg_color=BORDA).pack(fill="x", padx=20, pady=(0, 15))
        ctk.CTkLabel(resumo, text="FORMA DE PAGAMENTO", text_color=SECUNDARIO, font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=20)
        self.pagamento = ctk.CTkOptionMenu(resumo, values=["Pix", "Cartão", "Boleto"], command=self._alternar_parcelas, height=42, corner_radius=12, fg_color=ROSA, button_color=ROSA_ESCURO, button_hover_color=ROSA_ESCURO)
        self.pagamento.set("Pix")
        self.pagamento.pack(fill="x", padx=20, pady=(7, 12))

        self.parcelas_area = ctk.CTkFrame(resumo, fg_color="transparent")
        ctk.CTkLabel(self.parcelas_area, text="NÚMERO DE PARCELAS", text_color=SECUNDARIO, font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.parcelas = ctk.CTkOptionMenu(self.parcelas_area, values=[str(i) for i in range(1, 7)], command=self._atualizar_resumo, height=38, corner_radius=11, fg_color=ROSA, button_color=ROSA_ESCURO)
        self.parcelas.set("1")
        self.parcelas.pack(fill="x")
        self.detalhe_pagamento = ctk.CTkLabel(resumo, text="", text_color=SECUNDARIO, wraplength=280, justify="left", font=ctk.CTkFont(size=11))
        self.detalhe_pagamento.pack(anchor="w", padx=20, pady=(0, 12))

        total_area = ctk.CTkFrame(resumo, fg_color=ROSA_PALE, corner_radius=16, border_width=1, border_color=BORDA)
        total_area.pack(fill="x", padx=20, pady=(0, 16))
        self.total_titulo = ctk.CTkLabel(total_area, text="", text_color=ROSA_ESCURO, font=ctk.CTkFont(size=10, weight="bold"))
        self.total_titulo.pack(anchor="w", padx=14, pady=(12, 1))
        self.total_label = ctk.CTkLabel(total_area, text=moeda(0), text_color=ROSA_ESCURO, font=ctk.CTkFont(size=28, weight="bold"))
        self.total_label.pack(anchor="w", padx=14, pady=(0, 12))
        self.parcela_preview = ctk.CTkLabel(total_area, text="", text_color=SECUNDARIO, font=ctk.CTkFont(size=11))

        self.finalizar_btn = ctk.CTkButton(resumo, text="Finalizar compra  →", command=self.finalizar, height=45, corner_radius=13, fg_color=ROSA, hover_color=ROSA_ESCURO, font=ctk.CTkFont(size=13, weight="bold"))
        self.finalizar_btn.pack(fill="x", padx=20, pady=(0, 7))
        ctk.CTkButton(resumo, text="Continuar comprando", command=lambda: self.app.mostrar(TelaCatalogo), height=39, corner_radius=12, fg_color=ROSA_CLARO, hover_color="#F7D4E2", text_color=ROSA_ESCURO).pack(fill="x", padx=20, pady=(0, 18))
        self.atualizar()
        self._alternar_parcelas()

    def _carrinho(self):
        return self.loja.usuario_atual.carrinho

    def _objeto_pagamento(self):
        forma = self.pagamento.get()
        if forma == "Pix":
            return Pix()
        if forma == "Boleto":
            return Boleto()
        return Cartao(int(self.parcelas.get()))

    def _alternar_parcelas(self, _valor=None):
        if self.pagamento.get() == "Cartão":
            self.parcelas_area.pack(before=self.detalhe_pagamento, fill="x", padx=20, pady=(0, 10))
        else:
            self.parcelas_area.pack_forget()
        self._atualizar_resumo()

    def _atualizar_resumo(self, _valor=None):
        subtotal = self._carrinho().subtotal
        forma = self.pagamento.get()
        pagamento = self._objeto_pagamento()
        self.subtotal_label.configure(text=moeda(subtotal))
        self.total_titulo.configure(text=f"TOTAL PREVISTO · {forma.upper()}")
        self.total_label.configure(text=moeda(pagamento.calcular(subtotal)))
        if forma == "Pix":
            detalhe = "Desconto de 5% aplicado ao subtotal."
        elif forma == "Boleto":
            detalhe = "Taxa fixa de R$ 2,50 incluída no total."
        elif pagamento.parcelas >= 4:
            detalhe = "Cartão em até 6 vezes; acréscimo de 3% a partir de 4 parcelas."
        else:
            detalhe = "Cartão em até 6 vezes, sem juros em até 3 parcelas."
        self.detalhe_pagamento.configure(text=detalhe)
        if forma == "Cartão":
            self.parcela_preview.configure(text=f"{pagamento.parcelas}x de {moeda(pagamento.valor_parcela(subtotal))} por parcela")
            if not self.parcela_preview.winfo_manager():
                self.parcela_preview.pack(anchor="w", padx=14, pady=(0, 12))
        else:
            self.parcela_preview.pack_forget()

    def atualizar(self):
        for widget in self.lista.winfo_children():
            widget.destroy()
        itens = self._carrinho().itens
        unidades = sum(item.quantidade for item in itens)
        self.itens_titulo.configure(text=f"{unidades} unidade{'s' if unidades != 1 else ''}")
        if not itens:
            vazio = ctk.CTkFrame(self.lista, fg_color=ROSA_PALE, corner_radius=18)
            vazio.pack(fill="x", padx=6, pady=8)
            ctk.CTkLabel(vazio, text="♡", text_color=ROSA, font=ctk.CTkFont(size=40, weight="bold")).pack(pady=(18, 2))
            ctk.CTkLabel(vazio, text="Sua sacola está vazia", text_color=TEXTO, font=ctk.CTkFont(size=15, weight="bold")).pack(pady=3)
            ctk.CTkLabel(vazio, text="Escolha seus produtos favoritos no catálogo.", text_color=SECUNDARIO, font=ctk.CTkFont(size=11)).pack(pady=(0, 18))
            self.finalizar_btn.configure(state="disabled")
        else:
            self.finalizar_btn.configure(state="normal")
            simbolos = {"Eletronico": "✧", "Alimento": "♡", "Roupa": "✿"}
            for item in itens:
                linha = ctk.CTkFrame(self.lista, fg_color=ROSA_PALE, corner_radius=15)
                linha.pack(fill="x", padx=6, pady=6)
                icone = ctk.CTkFrame(linha, fg_color=ROSA_CLARO, corner_radius=12, width=48, height=48)
                icone.pack(side="left", padx=(10, 8), pady=10)
                icone.pack_propagate(False)
                ctk.CTkLabel(icone, text=simbolos.get(item.produto.categoria, "♡"), text_color=ROSA_ESCURO, font=ctk.CTkFont(size=23, weight="bold")).pack(expand=True)
                info = ctk.CTkFrame(linha, fg_color="transparent")
                info.pack(side="left", fill="both", expand=True, pady=10)
                ctk.CTkLabel(info, text=item.produto.nome, text_color=TEXTO, font=ctk.CTkFont(size=13, weight="bold"), anchor="w", wraplength=230).pack(anchor="w")
                ctk.CTkLabel(info, text=f"{item.produto.categoria} · {moeda(item.preco_unitario)} cada", text_color=SECUNDARIO, font=ctk.CTkFont(size=10), anchor="w").pack(anchor="w", pady=(3, 0))
                controles = ctk.CTkFrame(linha, fg_color="transparent")
                controles.pack(side="right", padx=10, pady=8)
                ctk.CTkLabel(controles, text=moeda(item.subtotal), text_color=ROSA_ESCURO, font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="e", pady=(0, 4))
                qtd_area = ctk.CTkFrame(controles, fg_color=BRANCO, corner_radius=10)
                qtd_area.pack(anchor="e")
                ctk.CTkButton(qtd_area, text="−", width=28, height=28, corner_radius=8, fg_color=ROSA_CLARO, hover_color="#F7D4E2", text_color=ROSA_ESCURO, command=lambda cod=item.produto.codigo, q=item.quantidade: self.alterar(cod, q - 1)).pack(side="left", padx=3, pady=3)
                ctk.CTkLabel(qtd_area, text=str(item.quantidade), width=22, text_color=TEXTO, font=ctk.CTkFont(size=12, weight="bold")).pack(side="left")
                ctk.CTkButton(qtd_area, text="+", width=28, height=28, corner_radius=8, fg_color=ROSA, hover_color=ROSA_ESCURO, command=lambda cod=item.produto.codigo, q=item.quantidade: self.alterar(cod, q + 1)).pack(side="left", padx=3, pady=3)
                ctk.CTkButton(controles, text="Remover", width=68, height=24, corner_radius=8, fg_color="transparent", hover_color=ROSA_CLARO, text_color=VERMELHO, font=ctk.CTkFont(size=10, weight="bold"), command=lambda cod=item.produto.codigo: self.remover(cod)).pack(anchor="e", pady=(3, 0))
        self._atualizar_resumo()

    def alterar(self, codigo, qtd):
        try:
            self.loja.alterar_quantidade_carrinho(codigo, qtd)
            self.atualizar()
        except Exception as exc:
            self.erro(exc)

    def remover(self, codigo):
        try:
            self.loja.remover_do_carrinho(codigo)
            self.atualizar()
        except Exception as exc:
            self.erro(exc)

    def finalizar(self):
        try:
            venda = self.loja.finalizar_compra(self._objeto_pagamento())
            self.sucesso(f"Compra finalizada!\nTotal pago: {moeda(venda.total)}\nPagamento: {venda.forma_pagamento.descricao}")
            self.app.mostrar(TelaCatalogo)
        except Exception as exc:
            self.erro(exc)

class TelaHistorico(TelaBase):
    def __init__(self, master):
        super().__init__(master)
        self.titulo_secao("Histórico de vendas", "Acompanhe os resultados e as compras realizadas na loja.")
        resumo = self.loja.resumo_vendas()
        indicadores = ctk.CTkFrame(self.conteudo, fg_color="transparent"); indicadores.pack(fill="x", pady=(0, 18))
        self._indicador(indicadores, "VENDAS REALIZADAS", str(resumo["quantidade_vendas"]))
        self._indicador(indicadores, "TOTAL DE PRODUTOS", str(resumo["quantidade_produtos"]))
        self._indicador(indicadores, "TOTAL VENDIDO", moeda(self.loja.total_vendido()))
        painel = ctk.CTkFrame(self.conteudo, fg_color=BRANCO, corner_radius=18, border_width=1, border_color=BORDA)
        painel.pack(fill="both", expand=True)
        ctk.CTkLabel(painel, text="Vendas recentes", text_color=TEXTO,
                     font=ctk.CTkFont(size=17, weight="bold")).pack(anchor="w", padx=18, pady=16)
        lista = ctk.CTkScrollableFrame(painel, fg_color="transparent"); lista.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        vendas = self.loja.historico_vendas()
        if not vendas:
            ctk.CTkLabel(lista, text="Ainda não há vendas registradas.", text_color=SECUNDARIO).pack(pady=30)
        for venda in reversed(vendas):
            card = ctk.CTkFrame(lista, fg_color=ROSA_PALE, corner_radius=12); card.pack(fill="x", padx=4, pady=5)
            data = venda.data_venda.strftime("%d/%m/%Y às %H:%M") if venda.data_venda else "—"
            descricao = " · ".join(f"{i.quantidade}x {i.produto.nome}" for i in venda.itens)
            info = ctk.CTkFrame(card, fg_color="transparent"); info.pack(side="left", fill="x", expand=True, padx=14, pady=11)
            ctk.CTkLabel(info, text=f"{venda.codigo}  ·  {venda.cliente}", text_color=TEXTO,
                         font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")
            ctk.CTkLabel(info, text=f"{data}  |  {descricao}", text_color=SECUNDARIO,
                         font=ctk.CTkFont(size=10), wraplength=700).pack(anchor="w", pady=(3, 0))
            ctk.CTkLabel(card, text=moeda(venda.total or 0), text_color=ROSA_ESCURO,
                         font=ctk.CTkFont(size=16, weight="bold")).pack(side="right", padx=18)

    @staticmethod
    def _indicador(pai, titulo, valor):
        card = ctk.CTkFrame(pai, fg_color=BRANCO, corner_radius=15, border_width=1, border_color=BORDA)
        card.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkLabel(card, text=titulo, text_color=SECUNDARIO,
                     font=ctk.CTkFont(size=9, weight="bold")).pack(anchor="w", padx=16, pady=(14, 5))
        ctk.CTkLabel(card, text=valor, text_color=ROSA_ESCURO,
                     font=ctk.CTkFont(size=23, weight="bold")).pack(anchor="w", padx=16, pady=(0, 14))
