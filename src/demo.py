from src.platform import BenefitsPlatform
p=BenefitsPlatform(); p.add_company('empresa-1','Empresa Exemplo')
card=p.add_employee('colab-1','empresa-1','Colaboradora Exemplo')
p.grant(card.id,'alimentacao','600'); p.grant(card.id,'refeicao','400')
print(p.purchase(card.id,'refeicao','35.90','Restaurante Exemplo','compra-1'))
print('saldos',card.balances); print('relatório',p.monthly_report('empresa-1'))
