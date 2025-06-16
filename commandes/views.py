from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from menus.models import Menu
from .models import Commande, LigneCommande
from comptes.decorators import client_required, gestionnaire_required
from django.http import JsonResponse
from django.template.loader import render_to_string
from django.http import HttpResponse
from django.core.paginator import Paginator
from django.db.models import Count
from django.utils.timezone import now
from datetime import timedelta


# ---- Partie Client ----

def ajouter_au_panier(request, numMenu):
    menu = get_object_or_404(Menu, pk=numMenu)
    qte = int(request.GET.get('qte', 1))

    panier = request.session.get('panier', {})
    panier[str(numMenu)] = panier.get(str(numMenu), 0) + qte
    request.session['panier'] = panier
    request.session.modified = True

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'success': True})

    return redirect('accueil')


def panier_count_view(request):
    panier = request.session.get('panier', {})
    count = sum(panier.values())
    return JsonResponse({'count': count})



def panier_contenu_ajax(request):
    panier = request.session.get('panier', {})
    panier_contenu = []
    total = 0

    for menu_id, quantite in panier.items():
        try:
            menu = Menu.objects.get(pk=int(menu_id))
            sous_total = menu.prix * quantite
            panier_contenu.append({
                'menu': menu,
                'quantite': quantite,
                'sous_total': sous_total
            })
            total += sous_total
        except Menu.DoesNotExist:
            continue

    html = render_to_string("panier_modal_content.html", {
        "panier_contenu": panier_contenu,
        "total_panier": total,
        "user": request.user
    })
    return HttpResponse(html)


@login_required
@client_required
def valider_commande(request):
    panier = request.session.get('panier', {})
    if not panier:
        messages.error(request, "Votre panier est vide.")
        return redirect('accueil')

    commande = Commande.objects.create(numUtil=request.user)


    for menu_id, quantite in panier.items():
        menu = get_object_or_404(Menu, pk=int(menu_id))
        LigneCommande.objects.create(numcom=commande, numMenu=menu, quantite=quantite)

    request.session['panier'] = {}
    request.session.modified = True

    messages.success(request, "Votre commande a été enregistrée avec succès.")
    return redirect('suivi_commandes')


def modifier_quantite_ajax(request, menu_id, action):
    panier = request.session.get('panier', {})
    menu_id = str(menu_id)

    if menu_id not in panier:
        return JsonResponse({'error': 'Menu non trouvé dans le panier'}, status=400)

    if action == "plus":
        panier[menu_id] += 1
    elif action == "moins":
        if panier[menu_id] > 1:
            panier[menu_id] -= 1
        else:
            del panier[menu_id]  # Supprimer si quantité atteind 0

    request.session['panier'] = panier
    request.session.modified = True

    # Recalculer la quantité, sous-total et total global
    quantite = panier.get(menu_id, 0)

    try:
        menu = Menu.objects.get(pk=int(menu_id))
        sous_total = float(menu.prix) * quantite
    except Menu.DoesNotExist:
        return JsonResponse({'error': 'Menu introuvable'}, status=404)

    total = sum(
        Menu.objects.get(pk=int(k)).prix * v
        for k, v in panier.items()
        if Menu.objects.filter(pk=int(k)).exists()
    )

    return JsonResponse({
        'quantite': quantite,
        'sous_total': sous_total,
        'total': float(total)
    })


def supprimer_du_panier_ajax(request, menu_id):
    panier = request.session.get('panier', {})
    menu_id = str(menu_id)

    if menu_id in panier:
        del panier[menu_id]
        request.session['panier'] = panier

    total = sum(Menu.objects.get(pk=int(k)).prix * v for k, v in panier.items())

    return JsonResponse({
        'success': True,
        'total': float(total)
    })


def vider_panier(request):
    request.session['panier'] = {}
    return redirect('accueil')

@login_required
@client_required
def suivi_commandes(request):
    commandes = Commande.objects.filter(numUtil=request.user).order_by('-dateCreation')
    return render(request, 'suivi.html', {'commandes': commandes})


@login_required
@client_required
def annuler_commande(request, commande_id):
    commande = get_object_or_404(Commande, numcom=commande_id, numUtil=request.user)
    if commande.statut == 'en_attente':
        commande.delete()
        messages.success(request, "Commande annulée.")
    else:
        messages.warning(request, "Impossible d'annuler cette commande.")
    return redirect('suivi_commandes')


# ---- Partie Gestionnaire ----

@login_required
@gestionnaire_required
def gestion_commandes(request):
    """Page de gestion des commandes avec pagination et statistiques."""
    commandes = Commande.objects.all().order_by('-dateCreation')

    # Pagination
    paginator = Paginator(commandes, 6)  # 6 par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Résumé des statuts
    stats = Commande.objects.values('statut').annotate(total=Count('statut'))
    stat_dict = {s['statut']: s['total'] for s in stats}

    context = {
        'page_obj': page_obj,
        'stat_dict': stat_dict,
    }
    return render(request, 'gestion.html', context)


@login_required
@gestionnaire_required
def modifier_statut(request, commande_id, new_statut):
    """Changer le statut d'une commande."""
    commande = get_object_or_404(Commande, numcom=commande_id)
    if new_statut in ['en_attente', 'en_preparation', 'prete', 'retiree', 'annulee']:
        commande.statut = new_statut
        commande.save()
    return redirect('gestion_commandes')


@login_required
@gestionnaire_required
def detail_commande(request, numcom):
    """Détails d'une seule commande."""
    cmd = get_object_or_404(Commande, pk=numcom)
    elements = cmd.lignes.all()
    return render(request, 'detail_commande.html', {
        'cmd': cmd,
        'elements': elements,
    })

@login_required
@gestionnaire_required
def dashboard_gestionnaire(request):
    commandes = Commande.objects.all().order_by('-dateCreation')

    # Pagination
    paginator = Paginator(commandes, 5)  # 5 commandes par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Stats
    stats = Commande.objects.values('statut').annotate(total=Count('statut'))
    stat_dict = {s['statut']: s['total'] for s in stats}

    # Graph data (7 derniers jours)
    last_7_days = now() - timedelta(days=6)
    daily = (
        Commande.objects.filter(dateCreation__date__gte=last_7_days.date())
        .extra(select={'day': "date(dateCreation)"})
        .values('day')
        .annotate(count=Count('numcom'))
        .order_by('day')
    )
    graph_labels = [str(d['day']) for d in daily]
    graph_values = [d['count'] for d in daily]

    context = {
        'page_obj': page_obj,
        'stat_dict': stat_dict,
        'graph_labels': graph_labels,
        'graph_values': graph_values,
    }
    return render(request, 'dashboard.html', context)







