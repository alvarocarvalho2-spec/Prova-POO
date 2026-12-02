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
        self.titulo_secao("Seu carrinho", "Revise os itens e escolha como deseja pagar.")
        corpo = ctk.CTkFrame(self.conteudo, fg_color="transparent"); corpo.pack(fill="both", expand=True)
        corpo.grid_columnconfigure(0, weight=3); corpo.grid_columnconfigure(1, weight=2); corpo.grid_rowconfigure(0, weight=1)
        painel = ctk.CTkFrame(corpo, fg_color=BRANCO, corner_radius=18, border_width=1, border_color=BORDA)
        painel.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        ctk.CTkLabel(painel, text="Itens selecionados", text_color=TEXTO,
                     font=ctk.CTkFont(size=17, weight="bold")).pack(anchor="w", padx=18, pady=16)
        self.lista = ctk.CTkScrollableFrame(painel, fg_color="transparent"); self.lista.pack(fill="both", expand=True, padx=10)
        self.selecionado = None
        resumo = ctk.CTkFrame(corpo, fg_color=BRANCO, corner_radius=18, border_width=1, border_color=BORDA)
        resumo.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(resumo, text="Resumo da compra", text_color=TEXTO,
                     font=ctk.CTkFont(size=17, weight="bold")).pack(anchor="w", padx=20, pady=(18, 20))
        self.subtotal_label = ctk.CTkLabel(resumo, text="Subtotal: R$ 0,00", text_color=SECUNDARIO)
        self.subtotal_label.pack(anchor="w", padx=20, pady=5)
        self.total_label = ctk.CTkLabel(resumo, text="Total: R$ 0,00", text_color=ROSA_ESCURO,
                                        font=ctk.CTkFont(size=22, weight="bold"))
        self.total_label.pack(anchor="w", padx=20, pady=(5, 20))
        ctk.CTkLabel(resumo, text="FORMA DE PAGAMENTO", text_color=SECUNDARIO,
                     font=ctk.CTkFont(size=10, weight="bold")).pack(anchor="w", padx=20)
        self.pagamento = ctk.CTkOptionMenu(resumo, values=["Pix", "Cartão", "Boleto"], fg_color=ROSA, button_color=ROSA_ESCURO)
        self.pagamento.pack(fill="x", padx=20, pady=(7, 12))
        self.parcelas = ctk.CTkOptionMenu(resumo, values=[str(i) for i in range(1, 7)], fg_color=ROSA, button_color=ROSA_ESCURO)
        self.parcelas.pack(fill="x", padx=20, pady=(0, 15))
        ctk.CTkButton(resumo, text="Finalizar compra", command=self.finalizar, height=44,
                      fg_color=ROSA, hover_color=ROSA_ESCURO).pack(fill="x", padx=20, pady=6)
        ctk.CTkButton(resumo, text="Voltar ao catálogo", command=lambda: self.app.mostrar(TelaCatalogo),
                      fg_color=ROSA_CLARO, hover_color="#F7D4E2", text_color=ROSA_ESCURO).pack(fill="x", padx=20, pady=(2, 18))
        self.pagamento.configure(command=self._alternar_parcelas)
        self.atualizar()

    def _carrinho(self): return self.loja.usuario_atual.carrinho

    def _alternar_parcelas(self, _valor=None):
        if self.pagamento.get() == "Cartão": self.parcelas.pack(fill="x", padx=20, pady=(0, 15))
        else: self.parcelas.pack_forget()

    def atualizar(self):
        for w in self.lista.winfo_children(): w.destroy()
        carrinho = self._carrinho()
        for item in carrinho.itens:
            linha = ctk.CTkFrame(self.lista, fg_color=ROSA_PALE, corner_radius=12); linha.pack(fill="x", padx=5, pady=5)
            info = ctk.CTkFrame(linha, fg_color="transparent"); info.pack(side="left", fill="x", expand=True, padx=12, pady=10)
            ctk.CTkLabel(info, text=item.produto.nome, text_color=TEXTO,
                         font=ctk.CTkFont(size=13, weight="bold")).pack(anchor="w")
            ctk.CTkLabel(info, text=f"{item.quantidade} × {moeda(item.preco_unitario)} = {moeda(item.subtotal)}",
                         text_color=SECUNDARIO, font=ctk.CTkFont(size=10)).pack(anchor="w")
            botoes = ctk.CTkFrame(linha, fg_color="transparent"); botoes.pack(side="right", padx=8)
            ctk.CTkButton(botoes, text="−", width=30, command=lambda cod=item.produto.codigo, q=item.quantidade: self.alterar(cod, q-1)).pack(side="left", padx=2)
            ctk.CTkButton(botoes, text="+", width=30, command=lambda cod=item.produto.codigo, q=item.quantidade: self.alterar(cod, q+1)).pack(side="left", padx=2)
            ctk.CTkButton(botoes, text="Remover", width=65, fg_color=ROSA_CLARO, hover_color="#F7D4E2",
                          text_color=ROSA_ESCURO, command=lambda cod=item.produto.codigo: self.remover(cod)).pack(side="left", padx=3)
        self.subtotal_label.configure(text=f"Subtotal: {moeda(carrinho.subtotal)}")
        self.total_label.configure(text=f"Total: {moeda(carrinho.subtotal)}")

    def alterar(self, codigo, qtd):
        try: self.loja.alterar_quantidade_carrinho(codigo, qtd); self.atualizar()
        except Exception as exc: self.erro(exc)

    def remover(self, codigo):
        try: self.loja.remover_do_carrinho(codigo); self.atualizar()
        except Exception as exc: self.erro(exc)

    def finalizar(self):
        try:
            forma = self.pagamento.get()
            pagamento = Pix() if forma == "Pix" else Boleto() if forma == "Boleto" else Cartao(int(self.parcelas.get()))
            venda = self.loja.finalizar_compra(pagamento)
            self.sucesso(f"Compra finalizada!\nTotal pago: {moeda(venda.total)}\nPagamento: {venda.forma_pagamento.descricao}")
            self.app.mostrar(TelaCatalogo)
        except Exception as exc: self.erro(exc)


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
