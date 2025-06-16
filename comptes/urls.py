from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login_view'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout_view'),
    path('parametres/', views.parametres_utilisateur, name='parametres'),
    path('accueil-gestionnaire/', views.accueil_gestionnaire, name='accueil_gestionnaire'),
]