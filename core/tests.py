import datetime as t
from django.test import TestCase
from .models import *
from .services import *
class Rules(TestCase):
    def setUp(s):
        s.u=User.objects.create_user('a',password='x');s.h=Home.objects.create(label='H',created_by=s.u);s.h.members.add(s.u);k=s.k=dict(home=s.h,created_by=s.u)
        p=Person.objects.create(name='P',sex='male',role='husband',**k);s.sc=Scenario.objects.create(plan='p',label='l',month=t.date(2027,1,1),**k)
        st=Stream.objects.create(scenario=s.sc,amount=200,type='salary',beneficiary=p,**k)
        s.n=Need.objects.create(label='fitness',category=Category.objects.create(label='c',**k),cost_min=1000,**k)
        Allocation.objects.create(stream=st,need=s.n,amount=200,method='cash',**k)
    def test_money(s):
        streams,needs,_=figures(s.h,s.sc);s.assertEqual((streams[0].balance,needs[0].rest),(0,800))
    def test_pages(s):
        s.client.force_login(s.u);b=f'/h/{s.h.pk}/'
        for u in ('/','/h/new/',b,b+'insights/',b+'family/',b+'need/new/',b+f'need/{s.n.pk}/',b+'edit/'): s.assertEqual(s.client.get(u).status_code,200,u)
        s.assertEqual(s.client.get(b+'need/similar/?q=physical wellness').json()['items'][0]['label'],'fitness')
        s.client.post(b+f'need/{s.n.pk}/hide/');s.n.refresh_from_db();s.assertFalse(s.n.is_active)
    def test_outsider(s):
        s.client.force_login(User.objects.create_user('b'));s.assertEqual(s.client.get(f'/h/{s.h.pk}/').status_code,404)
    def test_majority(s):
        s.n.voters.add(s.u);s.assertTrue(s.n.validated());s.h.members.add(User.objects.create_user('c'));s.assertFalse(s.n.validated())
