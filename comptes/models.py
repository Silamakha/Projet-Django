from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.

class Utilisateur(AbstractUser):

    ROLE_CHOICES = [
        ('client', 'Client'),
        ('gestionnaire', 'Gestionnaire'),
    ]
    
    numUtil = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    motDepass = models.CharField(max_length=20)  # Correspond au MLD
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client')
    tel = models.CharField(max_length=15, blank=True)
    dateCreation = models.DateTimeField(auto_now_add=True)
    
    USERNAME_FIELD = 'email' # authentification par email
    REQUIRED_FIELDS = ['nom', 'prenom']
    
    def __str__(self):
        return f"{self.prenom} {self.nom}"