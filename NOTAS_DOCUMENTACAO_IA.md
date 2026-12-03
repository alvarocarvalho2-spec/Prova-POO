# Notas para a documentação do projeto

Registro desta conversa para apoiar o PDF final exigido no enunciado. Não substitui o documento de 6 a 10 páginas nem o histórico das demais etapas.

## Pedido da dupla
Melhorar a tela do carrinho; manter o subtotal dos produtos; apresentar o total segundo o pagamento selecionado antes de finalizar; mostrar parcelas somente no cartão; preservar as regras da loja e guardar dados úteis para a documentação.

## Regras do Tema 3 confirmadas no enunciado e em modelo.py
- Eletrônicos: preço base + 10%.
- Alimentos: preço base - 5%; alimento vencido não pode ser vendido.
- Roupas GG: preço base + 8%.
- Subtotal: soma do preço final de cada produto vezes sua quantidade.
- Pix: desconto de 5% sobre o subtotal.
- Cartão: 1 a 6 parcelas; acréscimo de 3% a partir de 4 parcelas.
- Boleto: taxa de R$ 2,50.
- Carrinho valida quantidade e estoque. Venda registra pagamento, total e data, baixa estoque ao finalizar e limpa o carrinho após sucesso.
- As fórmulas ficam no modelo. A interface reutiliza Pix, Cartao e Boleto para calcular a prévia.

Referência: Trabalho Final - POO.pdf, Tema 3 e requisitos técnicos (páginas 2 e 3); modelo.py, classes Eletronico, Alimento, Roupa, Pix, Cartao, Boleto, Carrinho e Venda.

## Registro da conversa com IA
Ferramenta: ChatGPT / Codex. Etapa: correção e refinamento da interface.

| Pedido | Sugestão da IA | Decisão | Motivo |
|---|---|---|---|
| Atualizar total pela forma de pagamento, mostrar parcelas só no cartão e melhorar o carrinho. | Recalcular usando o objeto de pagamento existente em cada alteração; restringir parcelas ao cartão; aprimorar cartões de produto, resumo e estado vazio. | Aceitar a alteração da interface e manter modelo.py sem mudanças. | Evita duplicar regras e mantém estoque e finalização no modelo. |

Esta linha cobre apenas a conversa atual. O enunciado pede ao menos 8 decisões de IA; completar com as conversas reais das outras etapas, sem inventá-las.

## Problemas observados nesta revisão
1. A tela usava carrinho.subtotal como total, mesmo com uma forma de pagamento selecionada.
2. O seletor de parcelas era exibido ao abrir a tela sem verificar a forma escolhida.
3. A troca da forma de pagamento não atualizava a prévia; o total só refletia o pagamento ao confirmar a venda.

São problemas encontrados na implementação existente. Só classificá-los como “erros de código da IA” se a dupla confirmar que esses trechos foram gerados por IA. A autoria anterior não foi determinada nesta conversa.

## Pendências para o PDF final
O enunciado também pede capturas de tela, diagrama de classes, decisões de projeto, explicação dos pilares da POO ligada ao código, testes e saída, diário das cinco etapas, registro de uso de IA, três erros de IA confirmados, partes feitas sem IA e reflexão. Preencher isso com evidências e decisões reais da dupla.
