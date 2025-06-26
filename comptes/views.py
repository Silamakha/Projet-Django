from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout, update_session_auth_hash
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .decorators import gestionnaire_required  
from .models import Utilisateur
from .forms import ParametresForm, CustomPasswordChangeForm, LoginForm


def register(request):
    """
    Vue pour l'inscription d'un nouvel utilisateur.
    - Récupère les données du formulaire POST.
    - Vérifie si l'email existe déjà.
    - Crée un nouvel utilisateur avec le rôle 'client'.
    - Connecte automatiquement l'utilisateur après inscription.
    - Redirige vers la page d'accueil.
    """
    if request.method == 'POST':
        email = request.POST['email']
        tel = request.POST['tel']
        nom = request.POST['nom']
        prenom = request.POST['prenom']
        mot_de_passe = request.POST['mot_de_passe']

        if Utilisateur.objects.filter(email=email).exists():
            messages.error(request, "Cet email est déjà utilisé.")
        else:
            user = Utilisateur.objects.create_user(
                email=email,
                nom=nom,
                prenom=prenom,
                tel=tel,
                password=mot_de_passe,  # hashé automatiquement
                role='client'
            )
            login(request, user)
            messages.success(request, "Inscription réussie, bienvenue !")
            return redirect('accueil')

    return render(request, 'register.html')


def login_view(request):
    """
    Vue pour la connexion des utilisateurs.
    - Affiche un formulaire de connexion.
    - En cas de POST, valide le formulaire.
    - Authentifie l'utilisateur avec email et mot de passe.
    - Redirige vers l'accueil ou la gestion selon le rôle.
    - En cas d'échec, affiche un message d'erreur.
    """
    form = LoginForm()
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            user = authenticate(request, email=email, password=password)
            if user is not None:
                login(request, user)
                if user.role == 'gestionnaire':
                    return redirect('accueil_gestionnaire')
                else:
                    return redirect('accueil')
            else:
                form.add_error(None, "Identifiants invalides.")
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    """
    Vue pour déconnecter l'utilisateur.
    - Termine la session utilisateur.
    - Redirige vers la page d'accueil.
    """
    logout(request)
    return redirect('accueil')


@login_required
def parametres_utilisateur(request):
    """
    Vue pour modifier les paramètres du compte utilisateur.
    - Affiche un formulaire avec les infos actuelles.
    - Permet de modifier email, téléphone et mot de passe.
    - En cas de POST, valide et sauvegarde les changements.
    - Garde l'utilisateur connecté après changement de mot de passe.
    - Affiche des messages de succès ou d'erreur.
    """
    if request.method == 'POST':
        form = ParametresForm(request.POST, instance=request.user)
        mdp_form = CustomPasswordChangeForm(user=request.user, data=request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Les coordonnées ont été mises à jour.")
        else:
            messages.error(request, "Veuillez corriger les champs de coordonnées.")
        
        if request.POST.get('old_password'):  # Si changement de mot de passe demandé
            if mdp_form.is_valid():
                mdp_form.save()
                update_session_auth_hash(request, mdp_form.user)  # garde l'utilisateur connecté
                messages.success(request, "Le mot de passe a été changé.")
            else:
                messages.error(request, "Veuillez corriger le mot de passe.")
    else:
        form = ParametresForm(instance=request.user)
        mdp_form = CustomPasswordChangeForm(user=request.user)

    return render(request, 'parametres.html', {
        'form': form,
        'mdp_form': mdp_form
    })



@login_required
@gestionnaire_required
def accueil_gestionnaire(request):
    """
    Vue pour afficher la page d'accueil du gestionnaire.
    - Protégée par login et rôle gestionnaire.
    - Affiche une interface de gestion.
    """
    return render(request, 'accueil_gestionnaire.html')
