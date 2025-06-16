from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur
from django.forms import TextInput, Textarea
from django import forms
# Register your models here.




class UtilisateurAdminConfig(UserAdmin):
    model = Utilisateur
    search_fields = ('email', 'nom', 'prenom', 'role')
    list_filter = ('is_active', 'is_staff', 'role')
    ordering = ('-dateCreation',)
    list_display = ('email', 'nom', 'prenom', 'role', 'is_active', 'is_staff')

    fieldsets = (
        (None, {'fields': ('email', 'nom', 'prenom', 'password')}),
        ('Permissions', {'fields': ('is_staff', 'is_active', 'is_superuser', 'role', 'groups', 'user_permissions')}),
        ('Infos', {'fields': ('tel',)}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'nom', 'prenom', 'tel', 'password1', 'password2', 'is_active', 'is_staff', 'role')}
        ),
    )

admin.site.register(Utilisateur, UtilisateurAdminConfig)
