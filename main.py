"""Inicialização e dados demonstrativos do projeto."""

from datetime import date, timedelta

from interface import App
from modelo import Administrador, Alimento, Cliente, Eletronico, Loja, Roupa


def criar_loja_demo() -> Loja:
    produtos = [
        Eletronico("E001", "Fone Bluetooth", 100.00, 10, 12),
        Eletronico("E002", "Mouse sem fio", 80.00, 8, 6),
        Alimento("A001", "Arroz 5 kg", 30.00, 20, date.today() + timedelta(days=240)),
        Alimento("A002", "Biscoito", 6.00, 30, date.today() + timedelta(days=180)),
        Roupa("R001", "Camiseta", 50.00, 15, "M"),
        Roupa("R002", "Moletom", 100.00, 5, "GG"),
        Alimento("A099", "Suco vencido (teste)", 4.50, 3, date.today() - timedelta(days=1)),
    ]
    usuarios = [
        Cliente("ana", "Ana Souza", "ana123"),
        Cliente("bruno", "Bruno Lima", "bruno123"),
        Administrador("admin", "Camila Rocha", "admin123"),
        Administrador("gerente", "Diego Alves", "gerente123"),
    ]
    return Loja(produtos, usuarios)


def main() -> None:
    App(criar_loja_demo()).mainloop()


if __name__ == "__main__":
    main()