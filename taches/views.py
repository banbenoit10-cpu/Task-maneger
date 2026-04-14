from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import ensure_csrf_cookie
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Count, Q
import json
import random
from .models import Tache, ProfilUtilisateur
from .forms import TacheForm, ProfileForm, PasswordChangeCustomForm


# ── Citations motivantes ─────────────────────────────────────

CITATIONS = [
    ("Le secret pour avancer, c'est de commencer.", "Mark Twain"),
    ("La seule façon de faire du bon travail est d'aimer ce que vous faites.", "Steve Jobs"),
    ("Chaque accomplissement commence par la décision d'essayer.", "John F. Kennedy"),
    ("Le succès, c'est tomber sept fois et se relever huit.", "Proverbe japonais"),
    ("Ne remettez jamais à demain ce que vous pouvez faire aujourd'hui.", "Benjamin Franklin"),
    ("L'avenir appartient à ceux qui croient en la beauté de leurs rêves.", "Eleanor Roosevelt"),
    ("La discipline est le pont entre les objectifs et l'accomplissement.", "Jim Rohn"),
    ("Petit à petit, l'oiseau fait son nid.", "Proverbe français"),
    ("Le meilleur moment pour planter un arbre était il y a 20 ans. Le deuxième meilleur moment est maintenant.", "Proverbe chinois"),
    ("La persévérance n'est pas une longue course, c'est plusieurs courtes courses l'une après l'autre.", "Walter Elliot"),
]


def get_or_create_profil(user):
    """Récupère ou crée le profil gamifié d'un utilisateur."""
    profil, _ = ProfilUtilisateur.objects.get_or_create(utilisateur=user)
    return profil


# ── Authentification ─────────────────────────────────────────

def register(request):
    if request.method == "POST":
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        if not username or not password:
            return render(request, 'register.html', {"erreur": "Champs obligatoires"})
        try:
            user = User.objects.create_user(username=username, password=password)
            user.save()
            # Créer le profil gamifié
            ProfilUtilisateur.objects.create(utilisateur=user)
        except Exception:
            return render(request, 'register.html', {
                "erreur": "Utilisateur déjà existant"
            })
        return redirect('login')
    return render(request, 'register.html')


def user_login(request):
    if request.method == "POST":
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('liste_taches')
        else:
            return render(request, 'login.html', {
                "erreur": "Identifiants incorrects"
            })
    return render(request, 'login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


# ── Profil ───────────────────────────────────────────────────

@login_required
def profil(request):
    """Page de gestion du profil utilisateur."""
    user = request.user
    profil_user = get_or_create_profil(user)
    success = None
    erreur = None

    if request.method == "POST":
        action = request.POST.get('action', '')

        if action == 'update_profile':
            form_profile = ProfileForm(request.POST, instance=user)
            form_password = PasswordChangeCustomForm(user)
            if form_profile.is_valid():
                form_profile.save()
                success = "Profil mis à jour avec succès."
            else:
                erreur = "Erreur lors de la mise à jour du profil."

        elif action == 'change_password':
            form_profile = ProfileForm(instance=user)
            form_password = PasswordChangeCustomForm(user, request.POST)
            if form_password.is_valid():
                form_password.save()
                update_session_auth_hash(request, user)
                success = "Mot de passe modifié avec succès."
            else:
                erreur = "Erreur : vérifiez vos saisies."

        elif action == 'delete_account':
            user.delete()
            logout(request)
            return redirect('login')
        else:
            form_profile = ProfileForm(instance=user)
            form_password = PasswordChangeCustomForm(user)
    else:
        form_profile = ProfileForm(instance=user)
        form_password = PasswordChangeCustomForm(user)

    nb_taches = Tache.objects.filter(utilisateur=user).count()
    nb_terminees = Tache.objects.filter(utilisateur=user, statut='terminee').count()

    return render(request, 'profil.html', {
        'form_profile': form_profile,
        'form_password': form_password,
        'profil': profil_user,
        'nb_taches': nb_taches,
        'nb_terminees': nb_terminees,
        'success': success,
        'erreur': erreur,
    })


# ── Gestion des tâches (pages) ──────────────────────────────

@login_required
@ensure_csrf_cookie
def liste_taches(request):
    taches = Tache.objects.filter(utilisateur=request.user).order_by('-date_creation')
    return render(request, "liste_taches.html", {
        "taches": taches
    })


@login_required
def ajouter_tache(request):
    if request.method == "POST":
        form = TacheForm(request.POST)
        if form.is_valid():
            tache = form.save(commit=False)
            tache.utilisateur = request.user
            tache.save()
            return redirect("liste_taches")
    else:
        form = TacheForm()
    return render(request, "ajouter_tache.html", {
        "form": form
    })


@login_required
def supprimer_tache(request, id):
    tache = get_object_or_404(Tache, id=id, utilisateur=request.user)
    try:
        tache.delete()
    except Exception:
        return render(request, "erreur.html", {
            "message": "Erreur lors de la suppression"
        })
    return redirect("liste_taches")


# ── API JSON ─────────────────────────────────────────────────

@login_required
def api_taches(request):
    """Retourne la liste des tâches de l'utilisateur en JSON."""
    taches = Tache.objects.filter(utilisateur=request.user).order_by('-date_creation')
    now = timezone.now()
    data = []
    for t in taches:
        urgente = False
        en_retard = False
        deadline_str = None
        if t.deadline:
            deadline_str = t.deadline.strftime("%d/%m/%Y %H:%M")
            if t.statut != 'terminee':
                delta = (t.deadline - now).total_seconds()
                en_retard = delta < 0
                urgente = 0 < delta < 86400

        data.append({
            "id": t.id,
            "titre": t.titre,
            "description": t.description,
            "date_creation": t.date_creation.strftime("%d/%m/%Y %H:%M"),
            "priorite": t.priorite,
            "statut": t.statut,
            "emoji": t.emoji,
            "deadline": deadline_str,
            "urgente": urgente,
            "en_retard": en_retard,
            "xp_value": t.xp_value,
            "temps_travail_cumule": t.temps_travail_cumule,
            "date_debut_travail": t.date_debut_travail.isoformat() if t.date_debut_travail else None,
        })
    return JsonResponse(data, safe=False)


@login_required
@require_POST
def api_ajouter_tache(request):
    """Ajoute une tâche via API JSON."""
    try:
        body = json.loads(request.body)
        titre = body.get('titre', '').strip()
        description = body.get('description', '').strip()
        priorite = body.get('priorite', 'moyenne')
        emoji = body.get('emoji', '')
        deadline = body.get('deadline', None)

        if not titre:
            return JsonResponse({"error": "Le titre est obligatoire"}, status=400)

        tache = Tache(
            titre=titre,
            description=description,
            priorite=priorite,
            emoji=emoji,
            utilisateur=request.user,
        )
        if deadline:
            from datetime import datetime
            tache.deadline = datetime.fromisoformat(deadline)

        tache.save()

        return JsonResponse({
            "id": tache.id,
            "titre": tache.titre,
            "description": tache.description,
            "date_creation": tache.date_creation.strftime("%d/%m/%Y %H:%M"),
            "priorite": tache.priorite,
            "statut": tache.statut,
            "emoji": tache.emoji,
            "deadline": tache.deadline.strftime("%d/%m/%Y %H:%M") if tache.deadline else None,
            "urgente": False,
            "en_retard": False,
            "xp_value": tache.xp_value,
            "temps_travail_cumule": 0,
            "date_debut_travail": None,
        }, status=201)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


@login_required
@require_POST
def api_supprimer_tache(request, id):
    """Supprime une tâche via API JSON."""
    tache = get_object_or_404(Tache, id=id, utilisateur=request.user)
    try:
        tache.delete()
        return JsonResponse({"success": True})
    except Exception:
        return JsonResponse({"error": "Erreur lors de la suppression"}, status=500)


@login_required
@require_POST
def api_completer_tache(request, id):
    """Marque une tâche comme terminée et attribue les XP."""
    tache = get_object_or_404(Tache, id=id, utilisateur=request.user)
    if tache.statut == 'terminee':
        return JsonResponse({"error": "Tâche déjà terminée"}, status=400)

    # Arrêter le chronomètre si en cours
    if tache.statut == 'en_cours' and tache.date_debut_travail:
        elapsed = int((timezone.now() - tache.date_debut_travail).total_seconds())
        tache.temps_travail_cumule += max(elapsed, 0)
        tache.date_debut_travail = None

    tache.statut = 'terminee'
    tache.date_completion = timezone.now()
    tache.save()

    # Gamification : ajouter les XP
    profil_user = get_or_create_profil(request.user)
    xp_gained = tache.xp_value
    profil_user.ajouter_xp(xp_gained)

    return JsonResponse({
        "success": True,
        "xp_gained": xp_gained,
        "xp_total": profil_user.xp_total,
        "niveau": profil_user.niveau,
        "titre_niveau": profil_user.titre_niveau,
        "streak": profil_user.streak_jours,
        "progression": profil_user.xp_progression,
        "temps_travail_cumule": tache.temps_travail_cumule,
    })


@login_required
@require_POST
def api_changer_statut(request, id):
    """Change le statut d'une tâche."""
    tache = get_object_or_404(Tache, id=id, utilisateur=request.user)
    try:
        body = json.loads(request.body)
        nouveau_statut = body.get('statut', '')
        if nouveau_statut not in ['a_faire', 'en_cours', 'terminee']:
            return JsonResponse({"error": "Statut invalide"}, status=400)

        ancien_statut = tache.statut
        now = timezone.now()

        # Arrêter le chronomètre si la tâche était en cours
        if ancien_statut == 'en_cours' and tache.date_debut_travail:
            elapsed = int((now - tache.date_debut_travail).total_seconds())
            tache.temps_travail_cumule += max(elapsed, 0)
            tache.date_debut_travail = None

        # Démarrer le chronomètre si on passe en cours
        if nouveau_statut == 'en_cours':
            tache.date_debut_travail = now

        # Si on passe à terminée, attribuer XP
        if nouveau_statut == 'terminee' and ancien_statut != 'terminee':
            tache.statut = 'terminee'
            tache.date_completion = now
            tache.save()
            profil_user = get_or_create_profil(request.user)
            profil_user.ajouter_xp(tache.xp_value)
            return JsonResponse({
                "success": True,
                "xp_gained": tache.xp_value,
                "xp_total": profil_user.xp_total,
                "niveau": profil_user.niveau,
                "titre_niveau": profil_user.titre_niveau,
                "temps_travail_cumule": tache.temps_travail_cumule,
            })
        else:
            tache.statut = nouveau_statut
            if nouveau_statut != 'terminee':
                tache.date_completion = None
            tache.save()
            return JsonResponse({
                "success": True,
                "temps_travail_cumule": tache.temps_travail_cumule,
                "date_debut_travail": tache.date_debut_travail.isoformat() if tache.date_debut_travail else None,
            })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


@login_required
@require_POST
def api_modifier_tache(request, id):
    """Modifie une tâche existante."""
    tache = get_object_or_404(Tache, id=id, utilisateur=request.user)
    try:
        body = json.loads(request.body)
        if 'titre' in body:
            titre = body['titre'].strip()
            if not titre:
                return JsonResponse({"error": "Le titre est obligatoire"}, status=400)
            tache.titre = titre
        if 'description' in body:
            tache.description = body['description'].strip()
        if 'priorite' in body:
            if body['priorite'] in ['basse', 'moyenne', 'haute']:
                tache.priorite = body['priorite']
        if 'deadline' in body:
            if body['deadline']:
                from datetime import datetime
                tache.deadline = datetime.fromisoformat(body['deadline'])
            else:
                tache.deadline = None
        tache.save()

        now = timezone.now()
        urgente = False
        en_retard = False
        deadline_str = None
        if tache.deadline:
            deadline_str = tache.deadline.strftime("%d/%m/%Y %H:%M")
            if tache.statut != 'terminee':
                delta = (tache.deadline - now).total_seconds()
                en_retard = delta < 0
                urgente = 0 < delta < 86400

        return JsonResponse({
            "id": tache.id,
            "titre": tache.titre,
            "description": tache.description,
            "date_creation": tache.date_creation.strftime("%d/%m/%Y %H:%M"),
            "priorite": tache.priorite,
            "statut": tache.statut,
            "emoji": tache.emoji,
            "deadline": deadline_str,
            "urgente": urgente,
            "en_retard": en_retard,
            "xp_value": tache.xp_value,
            "temps_travail_cumule": tache.temps_travail_cumule,
            "date_debut_travail": tache.date_debut_travail.isoformat() if tache.date_debut_travail else None,
        })
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=400)


@login_required
def api_stats(request):
    """Retourne les statistiques de l'utilisateur."""
    user = request.user
    profil_user = get_or_create_profil(user)

    total = Tache.objects.filter(utilisateur=user).count()
    terminees = Tache.objects.filter(utilisateur=user, statut='terminee').count()
    en_cours = Tache.objects.filter(utilisateur=user, statut='en_cours').count()
    a_faire = Tache.objects.filter(utilisateur=user, statut='a_faire').count()
    taux = int((terminees / total) * 100) if total > 0 else 0

    # Citation aléatoire
    citation = random.choice(CITATIONS)

    return JsonResponse({
        "total": total,
        "terminees": terminees,
        "en_cours": en_cours,
        "a_faire": a_faire,
        "taux_completion": taux,
        "xp_total": profil_user.xp_total,
        "niveau": profil_user.niveau,
        "titre_niveau": profil_user.titre_niveau,
        "streak": profil_user.streak_jours,
        "progression": profil_user.xp_progression,
        "xp_prochain_niveau": profil_user.xp_niveau_suivant,
        "citation_texte": citation[0],
        "citation_auteur": citation[1],
    })


def api_auth_status(request):
    """Vérifie si l'utilisateur est connecté."""
    if request.user.is_authenticated:
        return JsonResponse({"authenticated": True, "username": request.user.username})
    return JsonResponse({"authenticated": False})
