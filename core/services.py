from difflib import SequenceMatcher
from .models import *
SYN=[{'fitness','physical wellness','sport','gym','bien-être physique'},{'food','groceries','nourriture','courses','alimentation'},{'car','vehicle','voiture','transport'},{'school','education','études','école'},{'house','housing','home','logement','maison'}]
def live(model,home): return model.objects.filter(home=home,is_active=True)
def similar(a,b):
    a,b=a.lower().strip(),b.lower().strip()
    return a in b or SequenceMatcher(None,a,b).ratio()>.6 or any(a in g and b in g for g in SYN)
def loops(need,deps):
    todo,seen=list(deps),set()
    while todo:
        n=todo.pop()
        if n.pk==need.pk: return True
        if n.pk not in seen: seen.add(n.pk); todo+=n.depends_on.all()
    return False
def figures(home,sc):
    streams=list(live(Stream,home).filter(scenario=sc)) if sc else []
    al=live(Allocation,home).filter(stream__is_active=True,need__is_active=True)
    for s in streams: s.balance=s.amount-sum(a.amount for a in al.filter(stream=s))
    saved=list(al.filter(stream__scenario__is_active=True,stream__scenario__plan=sc.plan,stream__scenario__kind=sc.kind,stream__scenario__month__lte=sc.month)) if sc else []
    needs=list(live(Need,home))
    for n in needs:
        mine=[a for a in saved if a.need_id==n.pk]
        n.target=n.cost_max or n.cost_min
        n.saved=sum(round(a.amount*a.rate,3) for a in mine)
        n.rest=n.target-n.saved
        n.pct=int(min(100,n.saved*100/n.target)) if n.target else 0
        n.links=';'.join(f'{a.stream_id}:{a.amount}' for a in mine)
        n.blocked=[d for d in n.depends_on.filter(is_active=True) if d.state!='completed']
    base=home.base_currency
    inc=sum(s.amount for s in streams if s.currency==base); left=sum(s.balance for s in streams if s.currency==base)
    totals=dict(income=inc,spent=inc-left,balance=left,needed=sum(max(n.rest,0) for n in needs if n.currency==base))
    return streams,needs,totals
