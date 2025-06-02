from django.shortcuts import render, redirect
from menus.models import Menu
from .models import Panier, LignePanier, Commande, LigneCommande
from django.contrib import messages

# Create your views here.


# def ajouter_au_panier(request, menu_id):
#     menu = Menu.objects.get(pk=menu_id)

#     if request.user.is_authenticated:
#         panier, _ = Panier.objects.get_or_create(numUtil=request.user)
#         ligne, created = LignePanier.objects.get_or_create(numPanier=panier, numMenu=menu)
#         if not created:
#             ligne.quantite += 1
#         ligne.save()
#     else:
#         panier_session = request.session.get('panier', {})
#         panier_session[str(menu_id)] = panier_session.get(str(menu_id), 0) + 1
#         request.session['panier'] = panier_session
#         messages.success(request, "Ajouté au panier temporaire.")

#     return redirect('accueil')


# def voir_panier(request):
#     lignes = []
#     total = 0

#     if request.user.is_authenticated:
#         try:
#             panier = Panier.objects.get(numUtil=request.user)
#             lignes = panier.lignes.all()
#             total = panier.total()
#         except Panier.DoesNotExist:
#             pass
#     else:
#         panier_session = request.session.get('panier', {})
#         for menu_id, qty in panier_session.items():
#             menu = Menu.objects.get(pk=int(menu_id))
#             lignes.append({'menu': menu, 'quantite': qty, 'sous_total': menu.prix * qty})
#             total += menu.prix * qty

#     return render(request, 'panier.html', {'lignes': lignes, 'total': total})