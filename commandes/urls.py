from django.urls import path
from . import views

urlpatterns = [
    path('ajouter/<int:numMenu>/', views.ajouter_au_panier, name='ajouter_au_panier'),
    path('count/', views.panier_count_view, name='panier_count'),
    path('panier/contenu/', views.panier_contenu_ajax, name='panier_contenu_ajax'),
    path('modifier/<int:menu_id>/<str:action>/', views.modifier_quantite_ajax, name='modifier_quantite_ajax'),
    path('supprimer/<int:menu_id>/', views.supprimer_du_panier_ajax, name='supprimer_du_panier_ajax'),
    path('vider/', views.vider_panier, name='vider_panier'),
    path('valider/', views.valider_commande, name='valider_commande'),
    path('suivi/', views.suivi_commandes, name='suivi_commandes'),
    path('annuler/<int:commande_id>/', views.annuler_commande, name='annuler_commande'),
    path('gestion/', views.gestion_commandes, name='gestion_commandes'),
    path('modifier_statut/<int:commande_id>/<str:new_statut>/', views.modifier_statut, name='modifier_statut'),
    path('dashboard/', views.dashboard_gestionnaire, name='dashboard_gestionnaire'),
    path('clients/', views.gestion_clients, name='gestion_clients'),
    path('commande/<int:numcom>/', views.detail_commande, name='detail_commande'),
    path('notifications/list/', views.notifications_list_ajax, name='notifications_list_ajax'),
]