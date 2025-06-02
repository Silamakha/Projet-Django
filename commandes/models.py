from django.db import models

# Create your models here.

from django.conf import settings
from menus.models import Menu

class Panier(models.Model):
    numPanier = models.AutoField(primary_key=True)
    numUtil = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, db_column='numUtil')
    dateCreation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Panier de {self.numUtil}"
    
    def total(self):
        total = 0
        for ligne in self.lignes.all():
            total += ligne.numMenu.prix * ligne.quantite
        return total

class LignePanier(models.Model):
    numLP = models.AutoField(primary_key=True)
    numPanier = models.ForeignKey(Panier, on_delete=models.CASCADE, related_name='lignes', db_column='numPanier')
    numMenu = models.ForeignKey(Menu, on_delete=models.CASCADE, db_column='numMenu')
    quantite = models.PositiveIntegerField(default=1)
    
    def __str__(self):
        return f"{self.quantite} x {self.numMenu.nom}"
    
    def sous_total(self):
        """Calcule le sous-total de la ligne"""
        return self.numMenu.prix * self.quantite

class Commande(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('en_preparation', 'En préparation'),
        ('prete', 'Prête à retirer'),
        ('retiree', 'Retirée'),
        ('annulee', 'Annulée'),
    ]
    
    numcom = models.AutoField(primary_key=True)
    numUtil = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='commandes', db_column='numUtil')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    dateCreation = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"Commande #{self.numcom} - {self.numUtil}"
    
    def total(self):
        """Calcule le total de la commande"""
        total = 0
        for ligne in self.lignes.all():
            total += ligne.numMenu.prix * ligne.quantite
        return total
    
    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"

class LigneCommande(models.Model):
    """Modèle pour les lignes de commande"""
    numLC = models.AutoField(primary_key=True)
    numcom = models.ForeignKey(Commande, on_delete=models.CASCADE, related_name='lignes', db_column='numcom')
    numMenu = models.ForeignKey(Menu, on_delete=models.CASCADE, db_column='numMenu')
    quantite = models.PositiveIntegerField(default=1)
    
    def __str__(self):
        return f"{self.quantite} x {self.numMenu.nom}"
    
    def sous_total(self):
        """Calcule le sous-total de la ligne"""
        return self.numMenu.prix * self.quantite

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