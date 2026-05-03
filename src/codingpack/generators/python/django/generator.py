import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


class PythonDjangoMixin:
    def generate_python_django(self):
        self._write_file("requirements.txt", '''Django==5.0.1
    djangorestframework==3.14.0
    django-cors-headers==4.3.1
    python-dotenv==1.0.0
    psycopg2-binary==2.9.9
    Pillow==10.1.0
    ''')
        self._write_file(".env", f'''DEBUG=True
    SECRET_KEY=django-insecure-{hashlib.md5(self.project_name.encode()).hexdigest()[:20]}
    DATABASE_URL=sqlite:///db.sqlite3
    ALLOWED_HOSTS=localhost,127.0.0.1
    ''')
        self._write_file("manage.py", f'''#!/usr/bin/env python3
    import os
    import sys

    def main():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', '{self.project_name}.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed?"
        ) from exc
    execute_from_command_line(sys.argv)

    if __name__ == '__main__':
    main()
    ''')
        self._make_executable("manage.py")
        self._write_file(f"{self.project_name}/__init__.py", "")
        self._write_file(f"{self.project_name}/settings.py", f'''
    import os
    from pathlib import Path
    from dotenv import load_dotenv

    load_dotenv()

    BASE_DIR = Path(__file__).resolve().parent.parent
    SECRET_KEY = os.getenv('SECRET_KEY')
    DEBUG = os.getenv('DEBUG', 'True') == 'True'
    ALLOWED_HOSTS = os.getenv('ALLOWED_HOSTS', '*').split(',')

    INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'corsheaders',
    'api',
    ]

    MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    ]

    ROOT_URLCONF = '{self.project_name}.urls'

    TEMPLATES = [
    {{
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {{
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        }},
    }},
    ]

    WSGI_APPLICATION = '{self.project_name}.wsgi.application'

    DATABASES = {{
    'default': {{
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }}
    }}

    AUTH_PASSWORD_VALIDATORS = [
    {{'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'}},
    {{'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'}},
    {{'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'}},
    {{'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'}},
    ]

    LANGUAGE_CODE = 'en-us'
    TIME_ZONE = 'UTC'
    USE_I18N = True
    USE_TZ = True

    STATIC_URL = 'static/'
    STATIC_ROOT = BASE_DIR / 'staticfiles'
    MEDIA_URL = 'media/'
    MEDIA_ROOT = BASE_DIR / 'media'

    DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

    CORS_ALLOW_ALL_ORIGINS = True

    REST_FRAMEWORK = {{
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 10
    }}
    ''')
        self._write_file(f"{self.project_name}/urls.py", f'''
    from django.contrib import admin
    from django.urls import path, include
    from django.conf import settings
    from django.conf.urls.static import static

    urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('api.urls')),
    ]

    if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    ''')
        self._write_file(f"{self.project_name}/wsgi.py", f'''
    import os
    from django.core.wsgi import get_wsgi_application

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', '{self.project_name}.settings')
    application = get_wsgi_application()
    ''')
        self._write_file(f"{self.project_name}/asgi.py", f'''
    import os
    from django.core.asgi import get_asgi_application

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', '{self.project_name}.settings')
    application = get_asgi_application()
    ''')
        self._write_file("api/__init__.py", "")
        self._write_file("api/models.py", '''
    from django.db import models

    class Item(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name
    ''')
        self._write_file("api/serializers.py", '''
    from rest_framework import serializers
    from .models import Item

    class ItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = Item
        fields = '__all__'
    ''')
        self._write_file("api/views.py", '''
    from rest_framework import viewsets
    from .models import Item
    from .serializers import ItemSerializer

    class ItemViewSet(viewsets.ModelViewSet):
    queryset = Item.objects.all()
    serializer_class = ItemSerializer
    ''')
        self._write_file("api/urls.py", '''
    from django.urls import path, include
    from rest_framework.routers import DefaultRouter
    from . import views

    router = DefaultRouter()
    router.register(r'items', views.ItemViewSet)

    urlpatterns = [
    path('', include(router.urls)),
    ]
    ''')
        self._write_file("api/admin.py", '''
    from django.contrib import admin
    from .models import Item

    @admin.register(Item)
    class ItemAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'created_at']
    search_fields = ['name']
    ''')
