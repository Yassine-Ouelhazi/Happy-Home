from django.db import models as m
from django.contrib.auth.models import AbstractUser
C=[(x,x) for x in ('TND','EUR','USD')]
def ch(s): return [(x,x.replace('_',' ')) for x in s.split()]
def money(**k): return m.DecimalField(max_digits=12,decimal_places=3,**k)
class User(AbstractUser):
    sex=m.CharField(max_length=6,choices=ch('male female'),default='male')
    birthday=m.DateField(null=True,blank=True); img=m.ImageField(upload_to='u',blank=True)
    can_login=m.BooleanField(default=True); subscription=m.BooleanField(default=True); auto_vote=m.BooleanField(default=False)
class Base(m.Model):
    is_active=m.BooleanField(default=True)
    created_by=m.ForeignKey(User,m.PROTECT,null=True,editable=False,related_name='+')
    created_at=m.DateTimeField(auto_now_add=True)
    class Meta: abstract=True
    def __str__(s): return getattr(s,'label',None) or getattr(s,'name',None) or f'{type(s).__name__} {s.pk}'
class Home(Base):
    label=m.CharField(max_length=80); bg_img=m.ImageField(upload_to='h',blank=True)
    base_currency=m.CharField(max_length=3,choices=C,default='TND')
    members=m.ManyToManyField(User,related_name='homes',blank=True)
    moderators=m.ManyToManyField(User,related_name='+',blank=True)
    def can_manage(s,u): return u==s.created_by or u in s.moderators.all()
class Item(Base):
    home=m.ForeignKey(Home,m.CASCADE,editable=False,related_name='+')
    class Meta: abstract=True
class Votable(Item):
    voters=m.ManyToManyField(User,blank=True,editable=False,related_name='+')
    class Meta: abstract=True
    def validated(s):
        who=s.home.members.filter(can_login=True)
        return s.voters.filter(pk__in=who).count()*2>who.count()
class Person(Item):
    name=m.CharField(max_length=80); sex=m.CharField(max_length=6,choices=ch('male female'))
    birthday=m.DateField(null=True,blank=True)
    role=m.CharField(max_length=12,choices=ch('husband wife son daughter relative connection'))
    user=m.ForeignKey(User,m.SET_NULL,null=True,blank=True,related_name='+')
class Category(Votable):
    label=m.CharField(max_length=60); description=m.TextField(blank=True)
    parent=m.ForeignKey('self',m.CASCADE,null=True,blank=True,related_name='+')
    color=m.CharField(max_length=7,blank=True,help_text='#RRGGBB, empty = automatic')
class Goal(Votable):
    label=m.CharField(max_length=80); description=m.TextField(blank=True)
    persons=m.ManyToManyField(Person,blank=True,related_name='+')
class Need(Votable):
    label=m.CharField(max_length=80); description=m.TextField(blank=True)
    category=m.ForeignKey(Category,m.PROTECT,related_name='+')
    cost_min=money(); cost_max=money(null=True,blank=True)
    currency=m.CharField(max_length=3,choices=C,default='TND')
    to_do_time=m.DateField(null=True,blank=True); deadline=m.DateField(null=True,blank=True)
    critical=m.BooleanField(default=False); priority=m.PositiveSmallIntegerField(default=3)
    state=m.CharField(max_length=12,choices=ch('idea to_do in_progress abandoned delayed postponed completed'),default='idea')
    members_in_need=m.ManyToManyField(Person,blank=True,related_name='+')
    goals=m.ManyToManyField(Goal,blank=True,related_name='+')
    depends_on=m.ManyToManyField('self',symmetrical=False,blank=True,related_name='+')
class Scenario(Votable):
    plan=m.CharField(max_length=60); label=m.CharField(max_length=60); month=m.DateField()
    kind=m.CharField(max_length=8,choices=ch('planned actual'),default='planned')
class Stream(Item):
    scenario=m.ForeignKey(Scenario,m.CASCADE,related_name='+'); amount=money()
    currency=m.CharField(max_length=3,choices=C,default='TND')
    type=m.CharField(max_length=10,choices=ch('salary loan freelance borrowed donation savings'))
    source_person=m.ForeignKey(Person,m.SET_NULL,null=True,blank=True,related_name='+')
    source_text=m.CharField(max_length=80,blank=True)
    beneficiary=m.ForeignKey(Person,m.PROTECT,related_name='+')
    def __str__(s): return f'{s.type}: {s.amount} {s.currency}'
class Allocation(Item):
    stream=m.ForeignKey(Stream,m.CASCADE,related_name='+'); need=m.ForeignKey(Need,m.CASCADE,related_name='+')
    amount=money()
    rate=m.DecimalField(max_digits=10,decimal_places=4,default=1,help_text='1 revenue currency unit = ? need currency units')
    method=m.CharField(max_length=14,choices=ch('cash card bank_transfer cheque'))
