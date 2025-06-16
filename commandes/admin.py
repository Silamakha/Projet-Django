from django.contrib import admin
from .models import  Commande, LigneCommande, Avis
# Register your models here.


admin.site.register(Commande)
admin.site.register(LigneCommande)
admin.site.register(Avis)

