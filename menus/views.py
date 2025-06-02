from django.shortcuts import render, get_object_or_404
from .models import Menu, Categorie

# Create your views here.
def accueil(request):
    menus = Menu.objects.filter(disponibilite=True)
    return render(request, 'accueil.html', {'menus': menus})


def menus_par_categorie(request, id):
    categorie = get_object_or_404(Categorie, numCat=id)
    menus = Menu.objects.filter(numCat=categorie)
    return render(request, 'menus_par_categorie.html', {
        'categorie': categorie,
        'menus': menus,
    })