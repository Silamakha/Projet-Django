from django.contrib import admin
from .models import Panier, LignePanier, Commande, LigneCommande, Avis
# Register your models here.

admin.site.register(Panier)
admin.site.register(LignePanier)
admin.site.register(Commande)
admin.site.register(LigneCommande)
admin.site.register(Avis)

# class LignePanierInline(admin.TabularInline):
#     model = LignePanier
#     extra = 0

# @admin.register(Panier)
# class PanierAdmin(admin.ModelAdmin):
#     list_display = ('numUtil', 'dateCreation', 'total')
#     inlines = [LignePanierInline]

# class LigneCommandeInline(admin.TabularInline):
#     model = LigneCommande
#     extra = 0
#     readonly_fields = ('sous_total',)

# @admin.register(Commande)
# class CommandeAdmin(admin.ModelAdmin):
#     list_display = ('numcom', 'numUtil', 'statut', 'dateCreation', 'total')
#     list_filter = ('statut', 'dateCreation')
#     search_fields = ('numcom', 'numUtil__email', 'numUtil__nom')
#     list_editable = ('statut',)
#     ordering = ('-dateCreation',)
#     inlines = [LigneCommandeInline]
    
#     fieldsets = (
#         ('Informations de la commande', {
#             'fields': ('numUtil', 'statut')
#         }),
#         ('Dates', {
#             'fields': ('dateCreation',),
#             'classes': ('collapse',)
#         }),
#     )
    
#     readonly_fields = ('dateCreation',)

# @admin.register(Avis)
# class AvisAdmin(admin.ModelAdmin):
#     list_display = ('numUtil', 'numMenu', 'note', 'dateCreation')
#     list_filter = ('note', 'dateCreation', 'numMenu__numCat')
#     search_fields = ('numUtil__email', 'numMenu__nom', 'commentaire')
#     ordering = ('-dateCreation',)
