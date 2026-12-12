from django.urls import path
from . import views

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('menus/par_categorie/<int:id>/', views.filter_by_category, name='filter_by_category'),
    path('menus/ajouter/', views.ajouter_menu, name='ajouter_menu'),
    path('menus/modifier/<int:numMenu>/', views.modifier_menu, name='modifier_menu'),
    path('menus/supprimer/<int:numMenu>/', views.supprimer_menu, name='supprimer_menu'),
    path('menus/<int:numMenu>/', views.detail_menu, name='detail_menu'),
    path('categories/ajouter/', views.ajouter_categorie, name='ajouter_categorie'),
    path('categories/modifier/<int:numCat>/', views.modifier_categorie, name='modifier_categorie'),
    path('categories/supprimer/<int:numCat>/', views.supprimer_categorie, name='supprimer_categorie'),
    path('avis/<int:menu_id>/', views.laisser_avis, name='laisser_avis'),
]