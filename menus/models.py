from django.db import models
from django.conf import settings

# Create your models here.

class Categorie(models.Model):
    numCat = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=100)
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"

class Menu(models.Model):
    numMenu = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=200)
    description = models.TextField()
    prix = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to='photos_menus/', blank=True, null=True)
    disponibilite = models.BooleanField(default=True)
    dateCreation = models.DateTimeField(auto_now_add=True)
    numCat = models.ForeignKey(Categorie, on_delete=models.CASCADE, related_name='menus', db_column='numCat')
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = "Menu"
        verbose_name_plural = "Menus"
        ordering = ['nom', '-prix', '-dateCreation']

class Avis(models.Model):
    """Modèle pour les avis clients"""
    numAvis = models.AutoField(primary_key=True)
    numUtil = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='avis', db_column='numUtil')
    numMenu = models.ForeignKey(Menu, on_delete=models.CASCADE, related_name='avis', db_column='numMenu')
    commentaire = models.TextField()
    note = models.IntegerField(choices=[(i, i) for i in range(1, 6)])  # Note de 1 à 5
    dateCreation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Avis de {self.numUtil} sur {self.numMenu}"
    
    class Meta:
        verbose_name = "Avis"
        verbose_name_plural = "Avis"
        unique_together = ['numUtil', 'numMenu']  # Un utilisateur ne peut donner qu'un avis par menu
        ordering = ['-dateCreation']
    