from django.urls import path
from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.conf import settings
from django.conf.urls.static import static
from core import views as v
P = 'h/<int:h>/'
urlpatterns = [path('admin/', admin.site.urls), path('login/', LoginView.as_view(template_name='login.html', authentication_form=v.Login)), path('logout/', LogoutView.as_view()),
               path('lang/<str:code>/', v.Lang.as_view()), path('', v.Homes.as_view()), path('h/new/',
                                                                                             v.HomeCreate.as_view()), path(P, v.Board.as_view()), path(P+'edit/', v.HomeUpdate.as_view()),
               path(P+'insights/', v.Insights.as_view()), path(P+'family/',
                                                               v.Family.as_view()), path(P+'<str:kind>/similar/', v.Similar.as_view()),
               path(P+'<str:kind>/new/', v.ItemCreate.as_view()), path(P+'<str:kind>/<int:pk>/', v.ItemUpdate.as_view()), path(P+'<str:kind>/<int:pk>/<str:act>/', v.ItemAction.as_view())]+static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
