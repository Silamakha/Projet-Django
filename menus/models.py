from django.db import models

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
        ordering = ['nom','prix','-dateCreation']