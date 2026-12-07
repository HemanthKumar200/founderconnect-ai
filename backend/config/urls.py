"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from . import api

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', api.health),
    path('api/profile/', api.profile_api),
    path('api/profile/parse-resume/', api.parse_resume),
    path('api/startups/', api.startups_api),
    path('api/startups/<int:pk>/', api.startup_detail),
    path('api/founders/', api.founders_api),
    path('api/founders/<int:pk>/', api.founder_detail),
    path('api/recommendations/', api.recommendations),
    path('api/emails/generate/', api.generate_email),
    path('api/emails/test-send/', api.test_send),
    path('api/outreach/', api.outreach_api),
    path('api/outreach/<int:pk>/', api.outreach_detail),
    path('api/dashboard/', api.dashboard),
]
