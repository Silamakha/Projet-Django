# ------------------------
# IMPORTS
# ------------------------

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.http import JsonResponse, HttpResponse
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.timezone import now
from django.db.models import Count, Sum, F, FloatField, ExpressionWrapper
from django.db.models.functions import ExtractWeekDay, ExtractMonth
from collections import defaultdict


from .models import Commande, LigneCommande, Menu
from comptes.models import Utilisateur
from comptes.decorators import client_required, gestionnaire_required



# ------------------------
# PARTIE CLIENT — PANIER
# ------------------------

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
    panier_contenu, total = [], 0

    for menu_id, quantite in panier.items():
        try:
            menu = Menu.objects.get(numMenu=int(menu_id))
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
            del panier[menu_id]

    request.session['panier'] = panier
    request.session.modified = True

    quantite = panier.get(menu_id, 0)

    try:
        menu = Menu.objects.get(numMenu=int(menu_id))
        sous_total = float(menu.prix) * quantite
    except Menu.DoesNotExist:
        return JsonResponse({'error': 'Menu introuvable'}, status=404)

    total = sum(
        Menu.objects.get(numMenu=int(k)).prix * v
        for k, v in panier.items()
        if Menu.objects.filter(numMenu=int(k)).exists()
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

    total = sum(Menu.objects.get(numMenu=int(k)).prix * v for k, v in panier.items())

    return JsonResponse({
        'success': True,
        'total': float(total)
    })


def vider_panier(request):
    request.session['panier'] = {}
    return redirect('accueil')


# ------------------------
# PARTIE CLIENT — COMMANDES
# ------------------------

@login_required
@client_required
def valider_commande(request):
    panier = request.session.get('panier', {})
    if not panier:
        messages.error(request, "Votre panier est vide.")
        return redirect('accueil')

    commande = Commande.objects.create(numUtil=request.user)
    for menu_id, quantite in panier.items():
        menu = get_object_or_404(Menu, numMenu=int(menu_id))
        LigneCommande.objects.create(numcom=commande, numMenu=menu, quantite=quantite)

    request.session['panier'] = {}
    request.session.modified = True

    messages.success(request, "Votre commande a été enregistrée avec succès.")
    return redirect('suivi_commandes')


@login_required
@client_required
def suivi_commandes(request):
    commandes = Commande.objects.filter(numUtil=request.user).order_by('-dateCreation')
    paginator = Paginator(commandes, 5)
    page = request.GET.get('page')
    page_obj = paginator.get_page(page)

    return render(request, 'suivi.html', {
        'commandes': commandes,
        'page_obj': page_obj
    })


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


@login_required
def notifications_list_ajax(request):
    commandes_pretes = Commande.objects.filter(numUtil=request.user, statut='prete').order_by('-dateCreation')
    count = commandes_pretes.count()

    html = ""
    if commandes_pretes.exists():
        for cmd in commandes_pretes:
            html += f"""
            <li>
              <a href="{reverse('suivi_commandes')}" class="dropdown-item small text-dark">
                <i class="fas fa-bell text-warning me-2"></i>
                Commande {cmd.numcom} prête à être retirée.
                <br><small class="text-muted">{cmd.dateCreation.strftime('%d/%m/%Y %H:%M')}</small>
              </a>
            </li>
            """
    else:
        html += '<li class="dropdown-item small text-muted text-center">Aucune commande prête</li>'

    return JsonResponse({"count": count, "html": html})


# ------------------------
#  PARTIE GESTIONNAIRE — COMMANDES
# ------------------------

@login_required
@gestionnaire_required
def gestion_commandes(request):
    commandes = Commande.objects.all().order_by('-dateCreation')
    paginator = Paginator(commandes, 6)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    stats = Commande.objects.values('statut').annotate(total=Count('statut'))
    stat_dict = {s['statut']: s['total'] for s in stats}

    return render(request, 'gestion.html', {
        'page_obj': page_obj,
        'stat_dict': stat_dict
    })


@login_required
@gestionnaire_required
def modifier_statut(request, commande_id, new_statut):
    commande = get_object_or_404(Commande, numcom=commande_id)

    if new_statut in ['en_attente', 'en_preparation', 'prete', 'retiree', 'annulee']:
        commande.statut = new_statut
        commande.save()

        if new_statut == 'prete':
            try:
                send_mail(
                    subject='Votre commande est prête',
                    message=f"Bonjour {commande.numUtil.prenom},\nVotre commande n°{commande.numcom} est prête à être retirée !",
                    from_email='salimakhadrameimt@gmail.com',
                    recipient_list=[commande.numUtil.email],
                    fail_silently=False
                )
                messages.success(request, f"Une notification a été envoyée à {commande.numUtil.email}.")
                commande.numUtil.last_notified = now()
                commande.numUtil.save()
            except Exception as e:
                messages.error(request, f"Erreur lors de l’envoi de l’email : {e}")

    return redirect('gestion_commandes')


@login_required
@gestionnaire_required
def detail_commande(request, numcom):
    cmd = get_object_or_404(Commande, pk=numcom)
    elements = cmd.lignes.all()
    return render(request, 'detail_commande.html', {
        'cmd': cmd,
        'elements': elements
    })


# ------------------------
#  DASHBOARD GESTIONNAIRE
# ------------------------


@login_required
@gestionnaire_required
def dashboard_gestionnaire(request):
    total_revenue = LigneCommande.objects.aggregate(
        total=Sum(ExpressionWrapper(F('quantite') * F('numMenu__prix'), output_field=FloatField()))
    )['total'] or 0

    total_orders = Commande.objects.count()
    average_cart = total_revenue / total_orders if total_orders > 0 else 0

    cancellations = Commande.objects.filter(statut='annulee').count()
    cancellation_ratio = (cancellations / total_orders) * 100 if total_orders > 0 else 0

    total_menu = Menu.objects.count()
    total_clients = Commande.objects.values('numUtil').distinct().count()
    total_commands = total_orders

    # Top 10 menus les plus commandés
    top_menu = LigneCommande.objects.values('numMenu__nom').annotate(
        total=Count('numMenu')
    ).order_by('-total')[:10]

    # Top 10 clients les plus actifs
    top_clients = Commande.objects.values('numUtil__email').annotate(
        total=Count('numcom')
    ).order_by('-total')[:10]

    # Commandes par jour de la semaine et statut
    orders_by_weekday_status = Commande.objects.annotate(
        weekday=ExtractWeekDay('dateCreation')  # 1 = dimanche ... 7 = samedi
    ).values('weekday', 'statut').annotate(
        total=Count('numcom')
    ).order_by('weekday')

    weekday_labels = ['Dim', 'Lun', 'Mar', 'Mer', 'Jeu', 'Ven', 'Sam']
    data_by_status = defaultdict(lambda: [0] * 7)

    for item in orders_by_weekday_status:
        index = (item['weekday'] - 1) % 7  # Convertit 1=dimanche à index 0
        data_by_status[item['statut']][index] = item['total']

    status_colors = {
        'en_attente': 'rgba(255, 206, 86, 0.7)',
        'en_preparation': 'rgba(54, 162, 235, 0.7)',
        'prete': 'rgba(40, 167, 69, 0.7)',
        'retiree': 'rgba(153, 102, 255, 0.7)',
        'annulee': 'rgba(220, 53, 69, 0.7)',
    }

    datasets = [{
        'label': statut,
        'data': data_by_status[statut],
        'backgroundColor': color,
        'borderColor': color,
        'borderWidth': 1
    } for statut, color in status_colors.items()]

    # Commandes par mois
    orders_by_month = Commande.objects.annotate(
        month=ExtractMonth('dateCreation')
    ).values('month').annotate(
        total=Count('numcom')
    ).order_by('month')

    months_labels = ['Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin', 
                     'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre']

    max_month_name = months_labels[int(orders_by_month[0]['month']) - 1] if orders_by_month else "Aucun"

    # Chiffre d'affaires par mois
    monthly_revenue = LigneCommande.objects.annotate(
        month=ExtractMonth('numcom__dateCreation')
    ).values('month').annotate(
        total=Sum(ExpressionWrapper(F('quantite') * F('numMenu__prix'), output_field=FloatField()))
    ).order_by('month')

    revenue_labels = []
    revenue_values = []
    for item in monthly_revenue:
        index = int(item['month']) - 1
        revenue_labels.append(months_labels[index])
        revenue_values.append(round(item['total'], 2) if item['total'] else 0)

    # Total par jour (pour ligne cumulée par semaine)
    total_per_day = [sum(values) for values in zip(*[d['data'] for d in datasets])]

    return render(request, 'dashboard.html', {
        'total_revenue': total_revenue,
        'average_cart': average_cart,
        'cancellation_ratio': cancellation_ratio,
        'total_menu': total_menu,
        'total_clients': total_clients,
        'total_commands': total_commands,
        'top_menu': top_menu,
        'top_clients': top_clients,
        'weekday_labels': weekday_labels,
        'datasets': datasets,
        'max_month_name': max_month_name,
        'total_per_day': total_per_day,
        'revenue_labels': revenue_labels,
        'revenue_values': revenue_values,
    })

    

# ------------------------
#  GESTION CLIENTS
# ------------------------

@login_required
@gestionnaire_required
def gestion_clients(request):
    sort = request.GET.get('sort')  # "depense" ou "commandes"
    clients = Utilisateur.objects.filter(role='client')

    for client in clients:
        orders = Commande.objects.filter(numUtil=client)
        client.nombre_commandes = orders.count()
        client.depense_total = sum([cmd.total() for cmd in orders])

    if sort == "depense":
        clients = sorted(clients, key=lambda x: x.depense_total, reverse=True)
    elif sort == "commandes":
        clients = sorted(clients, key=lambda x: x.nombre_commandes, reverse=True)

    return render(request, 'clients.html', {"clients": clients, "sort": sort})
