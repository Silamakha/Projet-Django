from django.shortcuts import render, get_object_or_404, redirect
from .models import Menu, Categorie
from .forms import MenuForm, CategorieForm
from django.contrib.auth.decorators import login_required
from comptes.decorators import gestionnaire_required
from django.contrib import messages
from django.core.paginator import Paginator



def accueil(request):
    # Récupère les filtres
    categorie_id = request.GET.get('categorie')
    query = request.GET.get('q')  # mot-clé recherché

    # Filtrage de base
    menus = Menu.objects.filter(disponibilite=True)

    if categorie_id:
        menus = menus.filter(numCat=categorie_id)
    if query:
        menus = menus.filter(nom__icontains=query)

    context = {
        'menus': menus,
        'categories': Categorie.objects.all(),
        'query': query,  # pour garder le champ rempli
        'categorie_id': categorie_id,
    }

    return render(request, 'accueil.html', context)

def filter_by_category(request, id):
    """Retourne le HTML des menus filtrés par catégorie."""
    if int(id) == 0:
        menus = Menu.objects.all()
    else:
        menus = Menu.objects.filter(numCat=id)

    return render(request, 'menu_list.html', {"menus": menus})


@login_required
@gestionnaire_required
def ajouter_menu(request):
    menus = Menu.objects.all()
    paginator = Paginator(menus, 6)  # 6 menus par page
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
    return render(request, 'formmenus.html', {
        'form': form,
        'page_obj': page_obj
    })


@login_required
@gestionnaire_required
def modifier_menu(request, numMenu):
    menu = get_object_or_404(Menu, numMenu=numMenu)
    if request.method == 'POST':
        form = MenuForm(request.POST, request.FILES, instance=menu)
        if form.is_valid():
            form.save()
            messages.success(request, "Le menu a été mis à jour.")
            return redirect('ajouter_menu')
    else:
        form = MenuForm(instance=menu)
    return render(request, 'modifier.html', {'form': form, 'menu': menu})

@login_required
@gestionnaire_required
def supprimer_menu(request, numMenu):
    menu = get_object_or_404(Menu, numMenu=numMenu)
    if request.method == 'POST':
        menu.delete()
        messages.success(request, "Le menu a été supprimé.")
        return redirect('ajouter_menu')
    return render(request, 'supprimer.html', {'menu': menu})

@login_required
@gestionnaire_required
def detail_menu(request, numMenu):
    menu = get_object_or_404(Menu, numMenu=numMenu)
    return render(request, 'detail.html', {'menu': menu})


@login_required
@gestionnaire_required
def lister_categories(request):
    categories = Categorie.objects.all()
    return render(request, 'formcategories.html', {
        'categories': categories
    })


@login_required
@gestionnaire_required
def ajouter_categorie(request):
    if request.method == 'POST':
        form = CategorieForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie ajoutée.")
            return redirect('lister_categories')
        else:
            messages.error(request, "Le formulaire est invalide.")
    else:
        form = CategorieForm()
    return render(request, 'ajout.html', {
        'form': form
    })


@login_required
@gestionnaire_required
def modifier_categorie(request, numCat):
    categorie = get_object_or_404(Categorie, numCat=numCat)
    if request.method == 'POST':
        form = CategorieForm(request.POST, instance=categorie)
        if form.is_valid():
            form.save()
            messages.success(request, "Catégorie modifiée.")
            return redirect('lister_categories')
        else:
            messages.error(request, "Le formulaire est invalide.")
    else:
        form = CategorieForm(instance=categorie)
    return render(request, 'mod.html', {
        'form': form,
        'categorie': categorie
    })


@login_required
@gestionnaire_required
def supprimer_categorie(request, numCat):
    categorie = get_object_or_404(Categorie, numCat=numCat)
    if request.method == 'POST':
        categorie.delete()
        messages.success(request, "Catégorie supprimée.")
        return redirect('lister_categories')
    return render(request, 'sup.html', {
        'categorie': categorie
    })






