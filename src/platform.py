from dataclasses import dataclass, field
from decimal import Decimal
from datetime import date
import itertools

CATEGORIES={'alimentacao','refeicao','mobilidade','cultura'}
class BenefitsError(Exception): pass
def money(v):
    d=Decimal(str(v))
    if d<=0: raise BenefitsError('valor deve ser positivo')
    return d.quantize(Decimal('0.01'))

@dataclass
class Card:
    id:str; employee_id:str; blocked:bool=False; limit:Decimal=Decimal('500.00')
    balances:dict=field(default_factory=dict); expires:dict=field(default_factory=dict)
@dataclass
class Tx:
    id:int; card_id:str; category:str; amount:Decimal; merchant:str; kind:str; key:str

class BenefitsPlatform:
    def __init__(self,today=None):
        self.companies={}; self.employees={}; self.cards={}; self.txs=[]; self.keys={}
        self._ids=itertools.count(1); self.today=today or date.today
    def add_company(self,cid,name):
        if cid in self.companies: raise BenefitsError('empresa já existe')
        self.companies[cid]=name
    def add_employee(self,eid,company_id,name):
        if company_id not in self.companies: raise BenefitsError('empresa não encontrada')
        self.employees[eid]={'company':company_id,'name':name}
        card=Card(id=f'card-{eid}',employee_id=eid,balances={c:Decimal('0.00') for c in CATEGORIES})
        self.cards[card.id]=card; return card
    def grant(self,card_id,category,amount,expires=None):
        if category not in CATEGORIES: raise BenefitsError('categoria inválida')
        card=self.cards[card_id]; amt=money(amount)
        card.balances[category]+=amt
        if expires: card.expires[category]=expires
        return self._record(card,category,amt,'empresa','credito',f'grant-{next(self._ids)}')
    def _record(self,card,cat,amt,merchant,kind,key):
        tx=Tx(next(self._ids),card.id,cat,amt,merchant,kind,key); self.txs.append(tx); return tx
    def purchase(self,card_id,category,amount,merchant,idempotency_key):
        if idempotency_key in self.keys: return self.keys[idempotency_key]
        if category not in CATEGORIES: raise BenefitsError('categoria inválida')
        card=self.cards.get(card_id)
        if not card: raise BenefitsError('cartão não encontrado')
        if card.blocked: raise BenefitsError('cartão bloqueado')
        exp=card.expires.get(category)
        if exp and self.today()>exp: raise BenefitsError('saldo expirado')
        amt=money(amount)
        if amt>card.limit: raise BenefitsError('acima do limite por transação')
        if card.balances[category]<amt: raise BenefitsError(f'saldo insuficiente em {category}')
        card.balances[category]-=amt
        tx=self._record(card,category,amt,merchant,'compra',idempotency_key)
        self.keys[idempotency_key]=tx; return tx
    def refund(self,tx_id):
        tx=next((t for t in self.txs if t.id==tx_id and t.kind=='compra'),None)
        if not tx: raise BenefitsError('transação não encontrada')
        if any(t.kind=='estorno' and t.key==f'refund-{tx_id}' for t in self.txs): raise BenefitsError('já estornada')
        self.cards[tx.card_id].balances[tx.category]+=tx.amount
        return self._record(self.cards[tx.card_id],tx.category,tx.amount,tx.merchant,'estorno',f'refund-{tx_id}')
    def set_blocked(self,card_id,blocked): self.cards[card_id].blocked=blocked
    def statement(self,card_id): return [t for t in self.txs if t.card_id==card_id]
    def monthly_report(self,company_id):
        total={}
        for t in self.txs:
            emp=self.cards[t.card_id].employee_id
            if self.employees[emp]['company']!=company_id: continue
            sign=1 if t.kind=='credito' else -1 if t.kind=='compra' else 1
            total[t.category]=total.get(t.category,Decimal('0.00'))+sign*t.amount
        return total
