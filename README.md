# Benefits Card Platform

Plataforma **simulada** de benefícios corporativos inspirada no domínio de empresas como a Alelo (cartões de alimentação/refeição e gestão para empresas e colaboradores).

> Projeto de portfólio, sem vínculo, sem marca/assets da Alelo e sem dinheiro real.

## Funcionalidades
- Empresa cadastra colaboradores e concede benefícios por categoria (alimentação, refeição, mobilidade, cultura)
- Saldo separado por categoria: alimentação não paga restaurante de refeição e vice-versa (regra configurável)
- Cartão com bloqueio/desbloqueio, limite por transação e expiração de saldo
- Transações idempotentes, estorno, extrato e relatório mensal da empresa
- Auditoria de operações e validações em português

```bash
python -m unittest discover -s tests -v
python -m src.demo
```
## Arquitetura
`src/platform.py` domínio · `src/demo.py` fluxo completo · `tests/` · `docs/regras-de-negocio.md`
