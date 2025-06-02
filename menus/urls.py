from django.urls import path
from . import views

urlpatterns = [
    path("", views.accueil, name='accueil'),
    path('categorie/<int:id>/', views.menus_par_categorie, name='menus_par_categorie'),
]