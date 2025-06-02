from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur
# Register your models here.


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    list_display = ('email', 'nom', 'prenom', 'role', 'is_active', 'dateCreation')
    list_filter = ('role', 'is_active', 'dateCreation')
    search_fields = ('email', 'nom', 'prenom')
    ordering = ('email',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Informations personnelles', {
            'fields': ('nom', 'prenom', 'tel', 'role')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations personnelles', {
            'fields': ('email', 'nom', 'prenom', 'tel', 'role')
        }),
    )
