# Bon Appétit : application web de commande de menus en ligne

Application web développée avec **Django** et **Bootstrap** pour le restaurant fictif *Bon Appétit*. Les clients commandent leurs menus en ligne et sont notifiés lorsque la commande est prête à être retirée sur place. Le gestionnaire du restaurant gère les menus, suit les commandes et analyse la demande grâce à un tableau de bord.

Projet réalisé dans le cadre d'un module de projet informatique (développement d'une application web de bout en bout, de la conception à la réalisation).

## Fonctionnalités

### Côté client
- Création de compte, connexion et déconnexion (authentification par email)
- Consultation des menus, avec filtre par catégorie et fiche détaillée
- Panier dynamique (ajout, modification des quantités, suppression, mise à jour sans rechargement de page)
- Validation et annulation d'une commande
- Suivi de l'état de ses commandes
- Notifications à l'écran et par email quand la commande est prête
- Avis et note (de 1 à 5) sur un menu, un seul avis par client et par menu
- Page de paramètres du compte

### Côté gestionnaire
- Gestion des menus : ajout, modification, suppression, image, prix, disponibilité
- Gestion des catégories
- Liste des commandes, détail d'une commande et changement de statut (en attente, en préparation, prête à retirer, retirée)
- Envoi automatique d'un email au client lorsque la commande passe à « prête à retirer »
- Gestion des clients
- Tableau de bord statistique (graphiques Chart.js) : commandes par menu, commandes par jour de la semaine, top des clients, etc.

### Rôles
Deux rôles sont gérés par le modèle utilisateur personnalisé : `client` et `gestionnaire`. L'accès aux vues est restreint par des décorateurs (`comptes/decorators.py`).

## Stack technique

| Élément | Choix |
|---|---|
| Langage | Python 3 |
| Framework | Django 5.2 |
| Base de données | SQLite | MySQL|
| Frontend | HTML, CSS, JavaScript, Bootstrap 5.3, Bootstrap Icons, Chart.js (via CDN) |
| Gestion des images | Pillow |
| Notifications email | SMTP (Gmail) via `django.core.mail` |

## Structure du projet

```
bonappetit/
├── bonappetit/     Configuration du projet (settings, urls)
├── menus/          Menus, catégories, avis, page d'accueil
├── commandes/      Panier, commandes, suivi, gestion, tableau de bord, notifications
├── comptes/        Utilisateur personnalisé, inscription, connexion, rôles
├── templates/      Gabarit de base (base.html)
├── static/         CSS, JavaScript, images
├── media/          Photos des menus (téléversées)
└── manage.py
```

## Modèle de données

- **Utilisateur** : nom, prénom, email (identifiant), téléphone, rôle
- **Categorie** : nom
- **Menu** : nom, description, prix, image, disponibilité, catégorie
- **Avis** : utilisateur, menu, note, commentaire
- **Commande** : utilisateur, statut, date de création
- **LigneCommande** : commande, menu, quantité

## Installation


```cmd
git clone https://github.com/Silamakha/Projet-Django.git
cd Projet-Django\bonappetit

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt 

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

L'application est ensuite disponible sur http://127.0.0.1:8000/ et l'interface d'administration Django sur http://127.0.0.1:8000/admin/.

### Créer un compte gestionnaire

Les inscriptions créent des comptes clients par défaut. Pour obtenir un gestionnaire, créez un utilisateur puis passez son champ `role` à `gestionnaire` depuis l'interface d'administration (`/admin/`), ou en shell :

```cmd
python manage.py shell
```

```python
from comptes.models import Utilisateur
u = Utilisateur.objects.get(email="gestionnaire@exemple.com")
u.role = "gestionnaire"
u.save()
```

### Configuration des emails

L'envoi des notifications utilise SMTP. Renseignez dans `bonappetit/settings.py` un compte d'envoi et son **mot de passe d'application** (jamais votre mot de passe principal) :

```python
EMAIL_HOST_USER = "votre.adresse@gmail.com"
EMAIL_HOST_PASSWORD = "votre-mot-de-passe-d-application"
```

Pour du développement sans compte SMTP, vous pouvez afficher les emails dans la console :

```python
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
```

## Parcours utilisateur

1. Le client s'inscrit et se connecte.
2. Il parcourt les menus, les ajoute au panier et valide sa commande.
3. Le gestionnaire voit la commande, la passe en préparation puis « prête à retirer ».
4. Le client reçoit une notification (écran et email) et vient retirer sa commande.

## Captures d'écran
<img width="2361" height="5247" alt="Capture d’écran_12-12-2026_13154_127 0 0 1" src="https://github.com/user-attachments/assets/3ecb2ee0-8f26-4748-a7cf-1c95b5697e91" />
<img width="1895" height="886" alt="Capture d&#39;écran 2026-12-12 131121" src="https://github.com/user-attachments/assets/2a2b3bc7-0a10-4b3f-a191-e7a0bc0df98b" />
<img width="1911" height="816" alt="Capture d&#39;écran 2026-12-12 131002" src="https://github.com/user-attachments/assets/d4ec48cf-2319-4714-ac4e-1dd396d33e65" />
<img width="1900" height="908" alt="Capture d&#39;écran 2026-12-12 130329" src="https://github.com/user-attachments/assets/8e22eecc-7e36-4965-8404-b3ab38f418ed" />
<img width="1882" height="876" alt="Capture d&#39;écran 2026-12-12 130353" src="https://github.com/user-attachments/assets/9390f3aa-7f70-46fd-9312-16c69d89fbcb" />
<img width="2356" height="3853" alt="Capture d’écran_12-12-2026_13533_127 0 0 1" src="https://github.com/user-attachments/assets/f5bfea94-a3e9-4de0-b45f-1780497cab0a" />
<img width="1893" height="912" alt="Capture d&#39;écran 2026-12-12 131714" src="https://github.com/user-attachments/assets/04f56432-5ec7-4bdd-921f-3b1f9cc3a262" />





