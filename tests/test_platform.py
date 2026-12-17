import unittest
from decimal import Decimal
from datetime import date
from src.platform import *
class T(unittest.TestCase):
 def setUp(self):
  self.p=BenefitsPlatform(today=lambda:date(2026,12,17))
  self.p.add_company('e1','Empresa'); self.card=self.p.add_employee('c1','e1','Ana')
  self.p.grant(self.card.id,'alimentacao','600'); self.p.grant(self.card.id,'refeicao','400')
 def test_purchase_category_balance(self):
  self.p.purchase(self.card.id,'refeicao','50','Restaurante','k1')
  self.assertEqual(self.card.balances['refeicao'],Decimal('350.00'))
  self.assertEqual(self.card.balances['alimentacao'],Decimal('600.00'))
 def test_insufficient_in_category(self):
  with self.assertRaises(BenefitsError): self.p.purchase(self.card.id,'cultura','10','Cinema','k2')
 def test_blocked_and_limit(self):
  with self.assertRaises(BenefitsError): self.p.purchase(self.card.id,'refeicao','999','R','k3')
  self.p.set_blocked(self.card.id,True)
  with self.assertRaises(BenefitsError): self.p.purchase(self.card.id,'refeicao','10','R','k4')
 def test_idempotent_and_refund(self):
  tx=self.p.purchase(self.card.id,'alimentacao','100','Mercado','k5')
  self.p.purchase(self.card.id,'alimentacao','100','Mercado','k5')
  self.assertEqual(self.card.balances['alimentacao'],Decimal('500.00'))
  self.p.refund(tx.id); self.assertEqual(self.card.balances['alimentacao'],Decimal('600.00'))
  with self.assertRaises(BenefitsError): self.p.refund(tx.id)
 def test_expired_and_report(self):
  self.p.grant(self.card.id,'mobilidade','100',expires=date(2026,12,1))
  with self.assertRaises(BenefitsError): self.p.purchase(self.card.id,'mobilidade','10','Ônibus','k6')
  self.assertEqual(self.p.monthly_report('e1')['alimentacao'],Decimal('600.00'))
if __name__=='__main__': unittest.main()
