import os,secrets
import sqlite3
import dj_database_url
from pathlib import Path
BASE_DIR=Path(__file__).resolve().parent.parent
K=BASE_DIR/'secret.txt'
if not K.exists(): K.write_text(secrets.token_urlsafe(50))
SECRET_KEY=K.read_text()
DEBUG=os.environ.get('DEBUG')=='1'
ALLOWED_HOSTS=['localhost','127.0.0.1','.pythonanywhere.com']
INSTALLED_APPS=['django.contrib.'+a for a in 'admin auth contenttypes sessions messages staticfiles'.split()]+['core']
MIDDLEWARE=['django.middleware.security.SecurityMiddleware','django.contrib.sessions.middleware.SessionMiddleware','django.middleware.common.CommonMiddleware','django.middleware.csrf.CsrfViewMiddleware','django.contrib.auth.middleware.AuthenticationMiddleware','django.contrib.messages.middleware.MessageMiddleware']
TEMPLATES=[{'BACKEND':'django.template.backends.django.DjangoTemplates','DIRS':[BASE_DIR/'templates'],'APP_DIRS':True,'OPTIONS':{'context_processors':['django.template.context_processors.request','django.contrib.auth.context_processors.auth','django.contrib.messages.context_processors.messages','core.views.words']}}]
ROOT_URLCONF='hh.urls'
DATABASES = {
    'default': dj_database_url.config(
        default='sqlite:///db.sqlite3',
        ssl_require=True
    )
}
# DATABASES= {
#    'default': {
#        'ENGINE': 'django.db.backends.postgresql',
#        'NAME': os.environ.get('DB_NAME'),
#        'USER': os.environ.get('DB_USER'),
#        'PASSWORD': os.environ.get('DB_PASSWORD'),
#        'HOST': os.environ.get('DB_HOST'),
#        'PORT': os.environ.get('DB_PORT', '5432'),
#    }
# }
# DATABASES={'default':{'ENGINE':'django.db.backends.sqlite3','NAME':BASE_DIR/'db.sqlite3'}}
AUTH_USER_MODEL='core.User'
DEFAULT_AUTO_FIELD='django.db.models.BigAutoField'
STATIC_URL='/static/';STATIC_ROOT=BASE_DIR/'static'
MEDIA_URL='/media/';MEDIA_ROOT=BASE_DIR/'media'
LOGIN_URL='/login/';LOGIN_REDIRECT_URL=LOGOUT_REDIRECT_URL='/'
