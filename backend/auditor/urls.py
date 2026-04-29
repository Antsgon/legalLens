from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Autenticación
    path('login/', auth_views.LoginView.as_view(
        template_name='registration/login.html',
        redirect_authenticated_user=True
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('registro/', views.registro_view, name='register'),

    # App principal
    path('', views.dashboard_view, name='dashboard'),
    path('subir/', views.upload_view, name='upload'),
    path('informe/<int:pk>/', views.report_view, name='report'),

    # Utilidades
    path('health/', views.health_check_view, name='health_check'),
]