from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from questoes import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='questoes/login.html'), name='login'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='questoes/login.html')),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
    path('', views.painel_estudo, name='painel_estudo'),
    path('meus-simulados/', views.meus_simulados, name='meus_simulados'),
    path('criar-simulado/', views.criar_simulado, name='criar_simulado'),
    path('carregar-simulado/<int:simulado_id>/', views.carregar_simulado, name='carregar_simulado'),
    path('excluir-simulado/<int:simulado_id>/', views.excluir_simulado, name='excluir_simulado'),
    path('responder/', views.responder_questao, name='responder_questao'),
    path('proxima/', views.proxima_questao, name='proxima_questao'),
    path('anterior/', views.questao_anterior, name='questao_anterior'),
    path('resultado/', views.resultado_simulado, name='resultado_simulado'),
    path('registrar/', views.registrar_usuario, name='registrar'),
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='questoes/password_reset_form.html'), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='questoes/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='questoes/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='questoes/password_reset_complete.html'), name='password_reset_complete'),
]