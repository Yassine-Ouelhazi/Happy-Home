from django import forms
from django.contrib.auth.mixins import LoginRequiredMixin as Auth,UserPassesTestMixin
from django.contrib.auth.forms import AuthenticationForm
from django.shortcuts import redirect,get_object_or_404
from django.http import Http404,JsonResponse
from django.utils.functional import cached_property
from django.views.generic import View,ListView,TemplateView,CreateView,UpdateView
from .models import *
from .services import *
KINDS={c.__name__.lower():c for c in (Person,Category,Goal,Need,Scenario,Stream,Allocation)}
W={k:v.split('|') for k,v in dict(homes='Home spaces|Espaces maison',new='New|Nouveau',board='Board|Tableau',insights='Insights|Analyses',family='Family|Famille',settings='Settings|Réglages',income='Total income|Revenu total',spent='Allocated|Affecté',balance='Available balance|Solde disponible',needed='Still needed|Reste à financer',budget='Budget board|Tableau budgétaire',search='Search needs|Chercher un besoin',links='Show links|Voir les liens',add='Add|Ajouter',need='Need|Besoin',person='Person|Personne',category='Category|Catégorie',goal='Goal|Objectif',scenario='Scenario|Scénario',stream='Income|Revenu',planned='Planned|Prévu',actual='Actual|Réel',left='left|restant',funded='Funded|Financé',available='Available|Disponible',save='Save|Enregistrer',cancel='Cancel|Annuler',hide='Delete|Supprimer',vote='Vote|Voter',login='Log in|Connexion',logout='Log out|Déconnexion',auto='Automatic vote|Vote automatique').items()}
HINTS={'#e58a34':'food nourriture alimentation','#8f6bd8':'house housing home maison logement','#438ed6':'family famille school health santé éducation','#d9668f':'lifestyle leisure loisirs travel','#c0392b':'car voiture transport'}
def words(r): i=int(r.session.get('lang')=='fr'); return {'L':{k:v[i] for k,v in W.items()}}
class Login(AuthenticationForm):
    def confirm_login_allowed(self,u):
        super().confirm_login_allowed(u)
        if not (u.can_login and u.subscription): raise forms.ValidationError('Access disabled. Contact the administrator.')
class Lang(View):
    def get(self,r,code): r.session['lang']=code; return redirect(r.META.get('HTTP_REFERER','/'))
class Scoped(Auth):
    @cached_property
    def home(self): return get_object_or_404(Home,pk=self.kwargs['h'],is_active=True,members=self.request.user)
    def get_context_data(self,**kw): return super().get_context_data(home=self.home,manage=self.home.can_manage(self.request.user),**kw)
class Homes(Auth,ListView):
    template_name='homes.html'; context_object_name='homes'
    def get_queryset(self): return self.request.user.homes.filter(is_active=True)
class HomeMixin:
    model=Home; template_name='form.html'; fields=['label','bg_img','base_currency','members','moderators']
    def get_success_url(self): return f'/h/{self.object.pk}/'
class HomeCreate(Auth,HomeMixin,CreateView):
    def form_valid(self,f):
        f.instance.created_by=self.request.user; res=super().form_valid(f); self.object.members.add(self.request.user); return res
class HomeUpdate(Auth,UserPassesTestMixin,HomeMixin,UpdateView):
    pk_url_kwarg='h'
    def test_func(self): o=self.get_object(); return o.members.contains(self.request.user) and o.can_manage(self.request.user)
class ItemMixin(Scoped):
    template_name='form.html'
    @property
    def model(self):
        if self.kwargs['kind'] not in KINDS: raise Http404
        return KINDS[self.kwargs['kind']]
    def get_queryset(self): return live(self.model,self.home)
    def get_form_class(self):
        return forms.modelform_factory(self.model,exclude=['is_active'],widgets={n:forms.DateInput(attrs={'type':'date'}) for n in ('birthday','month','deadline','to_do_time')})
    def get_initial(self): return self.request.GET.dict()
    def get_form(self):
        f=super().get_form()
        for x in f.fields.values():
            if isinstance(x,forms.ModelChoiceField):
                q=x.queryset.model; x.queryset=self.home.members.all() if q is User else live(q,self.home)
        if 'parent' in f.fields: f.fields['parent'].queryset=live(Category,self.home).filter(parent=None).exclude(pk=f.instance.pk)
        return f
    def form_valid(self,f):
        o,d=f.instance,f.cleaned_data; new=o.pk is None
        if self.model is Need and not new and loops(o,d['depends_on']): f.add_error('depends_on','Circular dependency')
        if self.model is Allocation and (d['amount']<=0 or d['rate']<=0): f.add_error('amount','Must be above 0')
        if f.errors: return self.form_invalid(f)
        if new: o.home,o.created_by=self.home,self.request.user
        if self.model is Category and not o.color:
            o.color=next((c for c,k in HINTS.items() if set(o.label.lower().split())&set(k.split())),'#16806a')
        f.save()
        if new and isinstance(o,Votable): o.voters.add(self.request.user)
        return redirect(f'/h/{self.home.pk}/')
class ItemCreate(ItemMixin,CreateView): pass
class ItemUpdate(ItemMixin,UpdateView): pass
class ItemAction(Scoped,View):
    def post(self,r,h,kind,pk,act):
        if kind not in KINDS: raise Http404
        o=get_object_or_404(live(KINDS[kind],self.home),pk=pk)
        if act=='hide': o.is_active=False; o.save()
        elif act=='vote' and isinstance(o,Votable): o.voters.add(r.user)
        return redirect(f'/h/{h}/')
class Similar(Scoped,View):
    def get(self,r,h,kind):
        m=KINDS.get(kind); q=r.GET.get('q','')
        if not m or not issubclass(m,Votable) or len(q)<3: return JsonResponse({'items':[]})
        return JsonResponse({'auto':r.user.auto_vote,'items':[{'id':o.pk,'label':o.label,'by':str(o.created_by),'voted':o.voters.contains(r.user)} for o in live(m,self.home) if similar(q,o.label)]})
class Board(Scoped,TemplateView):
    template_name='board.html'
    def get_context_data(self,**kw):
        scs=live(Scenario,self.home).order_by('month','pk'); s=self.request.GET.get('s','')
        sc=(scs.filter(pk=s).first() if s.isdigit() else None) or scs.last()
        streams,needs,totals=figures(self.home,sc)
        cols=[(c,[n for n in needs if (n.category.parent_id or n.category_id)==c.pk]) for c in live(Category,self.home).filter(parent=None)]
        twin={k:scs.filter(plan=sc.plan,month=sc.month,kind=k).first() for k in ('planned','actual')} if sc else {}
        return super().get_context_data(scs=scs,sc=sc,twin=twin,streams=streams,cols=cols,totals=totals,persons=live(Person,self.home),**kw)
class Insights(Scoped,TemplateView):
    template_name='insights.html'
    def get_context_data(self,**kw):
        rows=[(s,figures(self.home,s)[2]) for s in live(Scenario,self.home).order_by('month','pk')]
        return super().get_context_data(rows=rows,top=max([t['income'] for _,t in rows]+[1]),**kw)
class Family(Scoped,TemplateView):
    template_name='family.html'
    def get_context_data(self,**kw): return super().get_context_data(persons=live(Person,self.home),goals=live(Goal,self.home),cats=live(Category,self.home),**kw)
    def post(self,r,h):
        r.user.auto_vote=not r.user.auto_vote; r.user.save(); return redirect(r.path)
