from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Avg

from .models import Menu, Categorie, Avis
from commandes.models import Commande, LigneCommande
from .forms import MenuForm, CategorieForm, AvisForm
from comptes.decorators import gestionnaire_required

import random


def accueil(request):
    """Page d'accueil affichant les menus, filtrables par catégorie ou recherche."""
    categorie_id = request.GET.get('categorie')
    query = request.GET.get('q')

    menus_commandes = []
    if request.user.is_authenticated:
        menus_commandes = Menu.objects.filter(
            lignecommande__numcom__numUtil=request.user
        ).distinct()

    if categorie_id or query:
        menus = Menu.objects.filter(disponibilite=True)
        if categorie_id:
            menus = menus.filter(numCat=categorie_id)
        if query:
            menus = menus.filter(nom__icontains=query)

        menus = menus.annotate(moyenne_avis=Avg('avis__note'))

        context = {
            'menus': menus,
            'categories': Categorie.objects.all(),
            'query': query,
            'categorie_id': categorie_id,
            'mode_filtre': True,
            'menus_commandes': menus_commandes,
        }
        return render(request, 'accueil.html', context)

    categories = Categorie.objects.all()
    menus_par_categorie = []
    for cat in categories:
        menus_cat = list(Menu.objects.filter(numCat=cat, disponibilite=True)
                         .annotate(moyenne_avis=Avg('avis__note')))
        if menus_cat:
            random.shuffle(menus_cat)
            menus_par_categorie.append({
                'categorie': cat,
                'menus': menus_cat[:2]
            })

    context = {
        'categories': categories,
        'menus_par_categorie': menus_par_categorie,
        'mode_filtre': False,
        'menus_commandes': menus_commandes,
    }

    return render(request, 'accueil.html', context)


# def filter_by_category(request, id):
    
#     if int(id) == 0:
#         menus = Menu.objects.all()
#     else:
#         menus = Menu.objects.filter(numCat=id)

#     return render(request, 'menu_list.html', {"menus": menus})

# from django.db.models import Avg

def filter_by_category(request, id):
    """Retourne le HTML des menus filtrés par catégorie."""
    if int(id) == 0:
        menus = Menu.objects.filter(disponibilite=True)
    else:
        menus = Menu.objects.filter(numCat=id, disponibilite=True)

    # Ajout des moyennes d’avis
    menus = menus.annotate(moyenne_avis=Avg('avis__note'))

    # Menus commandés par l’utilisateur
    menus_commandes = []
    if request.user.is_authenticated:
        menus_commandes = Menu.objects.filter(
            lignecommande__numcom__numUtil=request.user
        ).distinct()

    return render(request, 'menu_list.html', {
        "menus": menus,
        "menus_commandes": menus_commandes  # pour les boutons d’avis
    })



@login_required
@gestionnaire_required
def ajouter_menu(request):
    """Ajout d'un nouveau menu avec pagination des menus existants."""
    menus = Menu.objects.all()
    paginator = Paginator(menus, 6)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)

    if request.method == 'POST':
        form = MenuForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Le menu a été ajouté.")
            return redirect('ajouter_menu')
        else:
            messages.error(request, "Le formulaire est invalide.")
    else:
        form = MenuForm()

    return render(request, 'formAjoutMenus.html', {
        'form': form,
        'page_obj': page_obj
    })


@login_required
@gestionnaire_required
def modifier_menu(request, numMenu):
    """Modification d'un menu existant."""
    menu = get_object_or_404(Menu, numMenu=numMenu)
    if request.method == 'POST':
        form = MenuForm(request.POST, request.FILES, instance=menu)
        if form.is_valid():
            form.save()
            messages.success(request, "Le menu a été mis à jour.")
            return redirect('ajouter_menu')
    else:
        form = MenuForm(instance=menu)
    return render(request, 'formModifierMenus.html', {'form': form, 'menu': menu})


@login_required
@gestionnaire_required
def supprimer_menu(request, numMenu):
    """Suppression d'un menu."""
    menu = get_object_or_404(Menu, numMenu=numMenu)
    if request.method == 'POST':
        menu.delete()
        messages.success(request, "Le menu a été supprimé.")
        return redirect('ajouter_menu')
    return render(request, 'formSupprimerMenus.html', {'menu': menu})


@login_required
@gestionnaire_required
def detail_menu(request, numMenu):
    """Affichage du détail d'un menu."""
    menu = get_object_or_404(Menu, numMenu=numMenu)
    return render(request, 'formDetailMenus.html', {'menu': menu})


@login_required
@gestionnaire_required
def ajouter_categorie(request):
    """Ajout d'une nouvelle catégorie avec pagination des catégories existantes."""
    categories = Categorie.objects.all()
    paginator = Paginator(categories, 6)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)

    if request.method == 'POST':
        form = CategorieForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "La catégorie a été ajoutée.")
            return redirect('ajouter_categorie')
        else:
            messages.error(request, "Le formulaire est invalide.")
    else:
        form = CategorieForm()

    return render(request, 'formAjoutCategories.html', {
        'form': form,
        'page_obj': page_obj
    })


@login_required
@gestionnaire_required
def modifier_categorie(request, numCat):
    """Modification d'une catégorie existante."""
    categorie = get_object_or_404(Categorie, numCat=numCat)
    if request.method == 'POST':
        form = CategorieForm(request.POST, instance=categorie)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie modifiée.")
            return redirect('ajouter_categorie')
        else:
            messages.error(request, "Le formulaire est invalide.")
    else:
        form = CategorieForm(instance=categorie)
    return render(request, 'formModifierCategories.html', {
        'form': form,
        'categorie': categorie
    })


@login_required
@gestionnaire_required
def supprimer_categorie(request, numCat):
    """Suppression d'une catégorie."""
    categorie = get_object_or_404(Categorie, numCat=numCat)
    if request.method == 'POST':
        categorie.delete()
        messages.success(request, "Catégorie supprimée.")
        return redirect('ajouter_categorie')
    return render(request, 'formSupprimerCategories.html', {
        'categorie': categorie
    })


def laisser_avis(request, menu_id):
    """Permet à un utilisateur de laisser un avis sur un menu uniquement s'il l'a commandé."""
    menu = get_object_or_404(Menu, pk=menu_id)

    deja_commande = LigneCommande.objects.filter(
        numMenu=menu,
        numcom__numUtil=request.user
    ).exists()

    if not deja_commande:
        messages.warning(request, "Vous devez avoir commandé ce menu pour laisser un avis.")
        return redirect('accueil')

    if Avis.objects.filter(numMenu=menu, numUtil=request.user).exists():
        messages.info(request, "Vous avez déjà laissé un avis pour ce menu.")
        return redirect('accueil')

    if request.method == 'POST':
        form = AvisForm(request.POST)
        if form.is_valid():
            avis = form.save(commit=False)
            avis.numMenu = menu
            avis.numUtil = request.user
            avis.save()
            return redirect('accueil')
    else:
        form = AvisForm()

    return render(request, 'avis_form.html', {'form': form, 'menu': menu})
