from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from . import models as M
class U(UserAdmin):
    fieldsets=UserAdmin.fieldsets+(('Happy Home',{'fields':('sex','birthday','img','can_login','subscription','auto_vote')}),)
    list_display=('username','can_login','subscription','last_login')
admin.site.register(M.User,U)
for x in (M.Home,M.Person,M.Category,M.Goal,M.Need,M.Scenario,M.Stream,M.Allocation):
    admin.site.register(x,list_display=('__str__','is_active','created_by','created_at'),list_filter=('is_active',))
