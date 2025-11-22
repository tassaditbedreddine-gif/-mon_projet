from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from main.models import Recruteur,Candidat
from .models import Annonce
from recruteur.models import Candidature
from django.utils import timezone

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from main.models import Recruteur
from .models import Annonce
from recruteur.models import Candidature

def dashboardr(request):
    print("✅ dashboard_recruteur appelé")
    user_id = request.session.get('user_id')
    
    # Vérification de l'authentification et du rôle
    if user_id is None or request.session.get('role') != 'recruteur':
        return redirect('login')

    try:
        # Récupération du recruteur
        recruteur = get_object_or_404(Recruteur, id=user_id)
        
        # =============================================
        # SECTION 1: STATISTIQUES PRINCIPALES
        # =============================================
        
        # Nouvelles candidatures (7 derniers jours)
        nouvelles_candidatures = Candidature.objects.filter(
            annonce__recruteur=recruteur,
            date_postulation__gte=timezone.now() - timezone.timedelta(days=7)
        ).count()
        
        # Total des candidatures
        total_candidatures = Candidature.objects.filter(
            annonce__recruteur=recruteur
        ).count()
        
        # Candidatures pertinentes (en revue)
        candidatures_pertinentes = Candidature.objects.filter(
            annonce__recruteur=recruteur,
            statut='en_revue'
        ).count()
        
        # Candidatures en attente de traitement
        candidatures_traitement = Candidature.objects.filter(
            annonce__recruteur=recruteur,
            statut='en_attente'
        ).count()

        # =============================================
        # SECTION 2: GESTION DES CANDIDATURES
        # =============================================
        
        # Base QuerySet pour les candidatures
        candidatures_list = Candidature.objects.filter(
            annonce__recruteur=recruteur
        ).select_related('candidat', 'annonce').order_by('-date_postulation')

        # Fonctionnalité de recherche
        search_query = request.GET.get('search', '')
        if search_query:
            candidatures_list = candidatures_list.filter(
                Q(candidat__prenom__icontains=search_query) |
                Q(candidat__nom__icontains=search_query) |
                Q(annonce__titre__icontains=search_query)
            )

        # Calcul des compteurs par statut
        total_count = candidatures_list.count()
        en_attente_count = candidatures_list.filter(statut='en_attente').count()
        en_revue_count = candidatures_list.filter(statut='en_revue').count()
        acceptee_count = candidatures_list.filter(statut='acceptee').count()

        # Pagination
        paginator = Paginator(candidatures_list, 10)
        page_number = request.GET.get('page', 1)
        page_obj = paginator.get_page(page_number)

        # =============================================
        # SECTION 3: STATISTIQUES ANNONCES (optionnel)
        # =============================================
        annonces_total = Annonce.objects.filter(recruteur=recruteur).count()
        annonces_publiees = Annonce.objects.filter(
            recruteur=recruteur, 
            publie=True
        ).count()
        annonces_brouillon = Annonce.objects.filter(
            recruteur=recruteur, 
            publie=False
        ).count()

    except Exception as e:
        messages.error(request, f"Une erreur est survenue: {str(e)}")
        return redirect('login')

    # Préparation du contexte
    context = {
        # Informations recruteur
        'recruteur': recruteur,
        
        # Statistiques principales
        'nouvelles_candidatures': nouvelles_candidatures,
        'total_candidatures': total_candidatures,
        'candidatures_pertinentes': candidatures_pertinentes,
        'candidatures_traitement': candidatures_traitement,
        
        # Gestion des candidatures
        'candidatures': page_obj.object_list,
        'page_obj': page_obj,
        'paginator': paginator,
        'search_query': search_query,
        
        # Compteurs pour les filtres
        'total_count': total_count,
        'en_attente_count': en_attente_count,
        'en_revue_count': en_revue_count,
        'acceptee_count': acceptee_count,
        
        # Statistiques annonces (optionnel)
        'annonces_total': annonces_total,
        'annonces_publiees': annonces_publiees,
        'annonces_brouillon': annonces_brouillon,
    }
    
    return render(request, 'recruteur/dash_recruteur.html', context)
from django.shortcuts import render
from recruteur.models import Annonce, Candidature
from django.core.paginator import Paginator



def annonces(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    recruteur = get_object_or_404(Recruteur, id=user_id)
    annonces_list = Annonce.objects.filter(recruteur=recruteur).order_by('-date_creation')

    # Ajouter le nombre de candidatures pour chaque annonce
    for annonce in annonces_list:
        annonce.nb_candidatures = Candidature.objects.filter(annonce=annonce).count()
        annonce.nb_nouvelles_candidatures = Candidature.objects.filter(annonce=annonce, statut='en_attente').count()

    # Pagination
    paginator = Paginator(annonces_list, 10)  # 10 annonces par page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'count_total': annonces_list.count(),
        'count_publie': annonces_list.filter(publie=True).count(),
        'count_brouillon': annonces_list.filter(publie=False).count(),
    }
    return render(request, 'recruteur/annonces.html', context)
from django.core.exceptions import ValidationError
@csrf_exempt
@require_POST
@login_required
def publier_annonce(request):
    try:
        # Vérifier que l'utilisateur est authentifié
        if not request.session.get('user_id'):
            return JsonResponse({'status': 'error', 'message': 'Non authentifié'}, status=401)

        # Récupérer le recruteur
        try:
            recruteur = Recruteur.objects.get(id=request.session.get('user_id'))
        except Recruteur.DoesNotExist:
            return JsonResponse({'status': 'error', 'message': 'Recruteur introuvable'}, status=404)

        # Charger et valider les données
        try:
            data = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Données JSON invalides'}, status=400)

        # Validation des champs obligatoires
        required_fields = [
            'titre', 'metier', 'lieu', 'typeLieu', 'experience',
            'niveauPoste', 'niveauEtude', 'typeContrat', 'description',
            'langueRequise'  # Champ obligatoire
        ]
        
        for field in required_fields:
            if field not in data or not data[field]:
                return JsonResponse({'status': 'error', 'message': f'Champ {field} manquant'}, status=400)

        # Validation des scores (optionnels mais doivent être entre 0 et 100 si présents)
        experience_score = data.get('experienceScore', 50)
        niveau_etude_score = data.get('niveauEtudeScore', 50)
        
        if not (0 <= int(experience_score) <= 100):
            return JsonResponse({
                'status': 'error', 
                'message': 'Le score d\'expérience doit être entre 0 et 100'
            }, status=400)
            
        if not (0 <= int(niveau_etude_score) <= 100):
            return JsonResponse({
                'status': 'error', 
                'message': 'Le score d\'étude doit être entre 0 et 100'
            }, status=400)

        # Création de l'annonce avec tous les champs
        annonce = Annonce(
            recruteur=recruteur,
            titre=data['titre'],
            metier=data['metier'],
            lieu=data['lieu'],
            type_lieu=data['typeLieu'],
            experience=data['experience'],
            experience_score=experience_score,
            niveau_poste=data['niveauPoste'],
            niveau_etude=data['niveauEtude'],
            niveau_etude_score=niveau_etude_score,
            type_contrat=data['typeContrat'],
            nombre_postes=data.get('nombrePostes', 1),
            description=data['description'],
            permis_requis=data.get('permisRequis', 'Aucun'),
            langue_requise=data['langueRequise'],
            matching_ia=data.get('matching_ia', True),
            anonyme=data.get('anonyme', False),
            publie=True
        )
        
        # Validation complète du modèle avant sauvegarde
        annonce.full_clean()
        annonce.save()

        return JsonResponse({
            'status': 'success',
            'message': 'Annonce publiée avec succès',
            'annonce_id': annonce.id
        }, status=201)

    except ValidationError as e:
        return JsonResponse({
            'status': 'error',
            'message': 'Données invalides',
            'errors': e.message_dict
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=400)
def detail_annonce(request, annonce_id):
    user_id = request.session.get('user_id')
    recruteur = Recruteur.objects.get(id=user_id)
    annonce = get_object_or_404(Annonce, id=annonce_id, recruteur=recruteur)
    
    return render(request, 'recruteur/detail_annonce.html', {
        'annonce': annonce,
        'recruteur': recruteur
    })

def modifier_annonce(request, annonce_id):
    if request.method == 'POST':
        user_id = request.session.get('user_id')
        recruteur = get_object_or_404(Recruteur, id=user_id)
        annonce = get_object_or_404(Annonce, id=annonce_id, recruteur=recruteur)
        
        # Mise à jour des champs de base
        annonce.titre = request.POST.get('titre')
        annonce.metier = request.POST.get('metier')
        annonce.lieu = request.POST.get('lieu')
        annonce.type_lieu = request.POST.get('type_lieu')
        annonce.experience = request.POST.get('experience')
        annonce.niveau_etude = request.POST.get('niveau_etude')
        annonce.type_contrat = request.POST.get('type_contrat')
        annonce.nombre_postes = request.POST.get('nombre_postes', 1)
        annonce.description = request.POST.get('description')
        annonce.permis_requis = request.POST.get('permis_requis', 'Aucun')
        annonce.langue_requise = request.POST.get('langue_requise', 'Français')
        
        # Mise à jour des scores de préférences
        experience_score = request.POST.get('experience_score')
        if experience_score:
            annonce.experience_score = int(experience_score)
            
        niveau_etude_score = request.POST.get('niveau_etude_score')
        if niveau_etude_score:
            annonce.niveau_etude_score = int(niveau_etude_score)
        # Mise à jour des nouveaux scores
        lieu_score = request.POST.get('lieu_score')
        if lieu_score:
            annonce.lieu_score = int(lieu_score)
            
        langue_score = request.POST.get('langue_score')
        if langue_score:
            annonce.langue_score = int(langue_score)
            
        permis_score = request.POST.get('permis_score')
        if permis_score:
            annonce.permis_score = int(permis_score)
        
        # Mise à jour des options
        annonce.matching_ia = 'matching_ia' in request.POST
        annonce.anonyme = 'anonyme' in request.POST
        
        # Publication si le bouton "Publier" a été cliqué
        if 'publier' in request.POST:
            annonce.publie = True
        
        annonce.save()
        messages.success(request, "L'annonce a été modifiée avec succès.")
        return redirect('recruteur:detail_annonce', annonce_id=annonce.id)
    
    return redirect('recruteur:annonces')
@require_POST
@login_required
def supprimer_annonce(request, annonce_id):
    user_id = request.session.get('user_id')
    recruteur = Recruteur.objects.get(id=user_id)
    annonce = get_object_or_404(Annonce, id=annonce_id, recruteur=recruteur)
    annonce.delete()
    
    return redirect('recruteur:annonces')

def off(request):
    annonces = Annonce.objects.filter(publie=True).order_by('-date_creation')
    
    search_query = request.GET.get('search', '')
    experience = request.GET.get('experience', '')
    type_contrat = request.GET.get('type_contrat', '')
    niveau_poste = request.GET.get('niveau_poste', '')
    niveau_etude = request.GET.get('niveau_etude', '')
    
    if search_query:
        annonces = annonces.filter(
            Q(titre__icontains=search_query) |
            Q(metier__icontains=search_query) |
            Q(lieu__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    if experience:
        annonces = annonces.filter(experience=experience)
    
    if type_contrat:
        annonces = annonces.filter(type_contrat=type_contrat)
    
    if niveau_poste:
        annonces = annonces.filter(niveau_poste=niveau_poste)
    
    if niveau_etude:
        annonces = annonces.filter(niveau_etude=niveau_etude)
    
    paginator = Paginator(annonces, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'count_total': annonces.count(),
    }
    
    return render(request, 'main/off.html', context)

# Vues simples pour les templates
def poste(request): return render(request, 'recruteur/poster1.html')
def postee(request): return render(request, 'recruteur/poster2.html')
def posteee(request): return render(request, 'recruteur/poster3.html')
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from main.models import Recruteur


def parametre(request):
    """Affiche et gère la page des paramètres du recruteur."""
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    recruteur = get_object_or_404(Recruteur, id=user_id)

    if request.method == 'POST':
        try:
            # Mise à jour des champs de base
            recruteur.nom = request.POST.get('nom')
            recruteur.prenom = request.POST.get('prenom')
            recruteur.telephone = request.POST.get('telephone')
            recruteur.email = request.POST.get('email')
            recruteur.entreprise = request.POST.get('entreprise')
            
            # Gestion de la photo de profil
            if 'photo_profil' in request.FILES:
                # Supprimer l'ancienne photo si elle existe
                if recruteur.photo_profil:
                    recruteur.photo_profil.delete()
                # Enregistrer la nouvelle photo
                recruteur.photo_profil = request.FILES['photo_profil']
            
            recruteur.save()
            messages.success(request, 'Vos informations ont été mises à jour avec succès.')
            return redirect('recruteur:parametre')
            
        except Exception as e:
            messages.error(request, f'Une erreur est survenue: {str(e)}')

    context = {
        'recruteur': recruteur,
    }
    return render(request, 'recruteur/parametre.html', context)

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from main.models import Recruteur  # Import depuis l'app main

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from main.models import Recruteur  # Import depuis l'app main

@login_required
def profil_recruteur(request):
    
    # Récupération via l'ID en session (comme dans votre code existant)
    recruteur = get_object_or_404(Recruteur, id=request.session.get('user_id'))
    
    context = {
        'recruteur': recruteur,
        'page_title': 'Mon Profil'
    }
    return render(request, 'recruteur/profil.html', context)


def offresc(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    # Récupérer le candidat connecté
    candidat = get_object_or_404(Candidat, id=user_id)

    # Récupérer toutes les annonces publiées
    annonces = Annonce.objects.filter(publie=True).order_by('-date_creation')
    
    # Gestion des filtres de recherche
    search_query = request.GET.get('search', '')
    experience = request.GET.get('experience', '')
    type_contrat = request.GET.get('type_contrat', '')
    niveau_poste = request.GET.get('niveau_poste', '')
    niveau_etude = request.GET.get('niveau_etude', '')
    
    # Appliquer les filtres
    if search_query:
        annonces = annonces.filter(
            Q(titre__icontains=search_query) |
            Q(metier__icontains=search_query) |
            Q(lieu__icontains=search_query) |
            Q(description__icontains=search_query)
        )
    
    if experience:
        annonces = annonces.filter(experience=experience)
    
    if type_contrat:
        annonces = annonces.filter(type_contrat=type_contrat)
    
    if niveau_poste:
        annonces = annonces.filter(niveau_poste=niveau_poste)
    
    if niveau_etude:
        annonces = annonces.filter(niveau_etude=niveau_etude)
    
    # Pagination
    paginator = Paginator(annonces, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Préparer le contexte
    context = {
        'candidat': candidat,  # Ajout du candidat au contexte
        'page_obj': page_obj,
        'search_query': search_query,
        'count_total': annonces.count(),
        'experience_choices': Annonce._meta.get_field('experience').choices if hasattr(Annonce, 'experience') else [],
        'type_contrat_choices': Annonce._meta.get_field('type_contrat').choices if hasattr(Annonce, 'type_contrat') else [],
        'niveau_poste_choices': Annonce._meta.get_field('niveau_poste').choices if hasattr(Annonce, 'niveau_poste') else [],
        'niveau_etude_choices': Annonce._meta.get_field('niveau_etude').choices if hasattr(Annonce, 'niveau_etude') else [],
    }
    
    return render(request, 'candidat/offresc.html', context)






from django.shortcuts import render, get_object_or_404
from main.models import Candidat
from recruteur.models import Candidature

def detail_candidature(request, candidature_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    # Récupérer la candidature et vérifier qu'elle appartient bien au recruteur connecté
    candidature = get_object_or_404(Candidature, id=candidature_id)
    recruteur = get_object_or_404(Recruteur, id=user_id)
    
    if candidature.annonce.recruteur != recruteur:
        return redirect('recruteur:dashboardr')

    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'revue':
            candidature.statut = 'en_revue'
            messages.success(request, 'La candidature a été marquée comme pertinente.')
        elif action == 'accepter':
            candidature.statut = 'acceptee'
            messages.success(request, 'La candidature a été acceptée.')
        elif action == 'refuser':
            candidature.statut = 'refusee'
            messages.success(request, 'La candidature a été refusée.')
        
        candidature.date_reponse = timezone.now()
        candidature.save()
        return redirect('recruteur:detail_candidature', candidature_id=candidature.id)

    # Récupérer le candidat associé
    candidat = candidature.candidat

    context = {
        'recruteur': recruteur,
        'candidature': candidature,
        'candidat': candidat,
        'experiences': candidat.experiences.all(),
        'formations': candidat.formations.all(),
        'competences': candidat.competences.all(),
        'langues': candidat.langues.all(),
    }
    return render(request, 'recruteur/detail_candidature.html', context)

from django.core.paginator import Paginator
from django.shortcuts import render
from .models import Candidature
from django.http import JsonResponse
import PyPDF2
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np


from PIL import Image
import io
import pytesseract
import google.generativeai as genai
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
import os
import re
from .models import Annonce, Candidature
from main.models import Recruteur

import os
import json
import PyPDF2
import pytesseract
from PIL import Image
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
import google.generativeai as genai

import os
import json
import logging
import PyPDF2
import pytesseract
from PIL import Image
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
import google.generativeai as genai
import concurrent.futures
import time
from pdf2image import convert_from_path
from .models import Recruteur, Annonce, Candidature

# Configuration du logging
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Configuration Gemini
GOOGLE_API_KEY = 'AIzaSyBDMrhTsFMRfHdQs89FWt0kd2Rl19QVVj8'
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')

def extract_text_from_pdf(pdf_path):
    """Extrait le texte d'un PDF avec fallback OCR"""
    text = ""
    try:
        # Essai d'extraction directe
        with open(pdf_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page in pdf_reader.pages:
                text += page.extract_text() or ""
        
        # Fallback OCR si peu de texte
        if len(text.strip()) < 200:
            images = convert_from_path(pdf_path)
            for img in images:
                text += pytesseract.image_to_string(img, lang='eng+fra+spa+deu+por+ita+ara')
                img.close()
    except Exception as e:
        logger.error(f"Erreur extraction texte: {str(e)}")
    
    return text.strip()

def calculate_weighted_score(analysis, annonce_experience):
    """Calcule un score pondéré avec accent sur l'expérience"""
    # Coefficients de pondération
    WEIGHTS = {
        'experience': 0.50,  # 50% du score
        'metier': 0.30,      # 30% du score
        'education': 0.20    # 20% du score
    }
    
    # Score de base
    exp_score = analysis['experience_match']['score']
    metier_score = analysis['metier_match']['score']
    edu_score = analysis['education_match']['score']
    
    # Ajustement basé sur le niveau d'expérience requis
    experience_required = annonce_experience
    if experience_required in ['1-3 ans', '3-5 ans']:
        # Pénalité si expérience insuffisante
        if "insuffisant" in analysis['experience_match'].get('points_faibles', "").lower():
            exp_score = max(0, exp_score - 20)
    elif experience_required in ['5-10 ans', '10+ ans']:
        # Bonus si expérience supérieure
        if "expérimenté" in analysis['experience_match'].get('points_forts', "").lower():
            exp_score = min(100, exp_score + 15)
    
    # Calcul du score pondéré
    weighted_score = (
        exp_score * WEIGHTS['experience'] +
        metier_score * WEIGHTS['metier'] +
        edu_score * WEIGHTS['education']
    )
    
    return int(weighted_score)

def process_candidature(candidature, system_prompt):
    """Traite une candidature individuelle avec focus sur les critères pondérés"""
    try:
        if not candidature.cv or not os.path.exists(candidature.cv.path):
            logger.warning(f"CV manquant pour candidature {candidature.id}")
            return None

        start_time = time.time()
        
        # Extraction préalable du texte pour logging
        raw_text = extract_text_from_pdf(candidature.cv.path)
        logger.debug(f"Texte extrait du CV {candidature.id}: {raw_text[:200]}...")
        
        # Envoi à l'API Gemini
        with open(candidature.cv.path, 'rb') as f:
            pdf_data = f.read()

        response = model.generate_content(
            contents=[
                {"role": "user", "parts": [{"text": system_prompt}]},
                {"role": "user", "parts": [{"mime_type": "application/pdf", "data": pdf_data}]}
            ],
            generation_config={
                "temperature": 0.2,  # Plus précis
                "top_p": 0.7,
                "max_output_tokens": 4096  # Pour analyses détaillées
            }
        )

        # Traitement de la réponse
        raw_response = response.text.strip().replace('```json', '').replace('```', '')
        analysis = json.loads(raw_response)
        
        # Log des résultats
        processing_time = time.time() - start_time
        logger.info(
            f"CV {candidature.id} traité en {processing_time:.2f}s - "
            f"Exp: {analysis['experience_match']['score']}, "
            f"Édu: {analysis['education_match']['score']}, "
            f"Lieu: {analysis.get('lieu_match', {}).get('score', 0)}, "
            f"Langue: {analysis.get('langue_match', {}).get('score', 0)}, "
            f"Permis: {analysis.get('permis_match', {}).get('score', 0)}"
        )

        return {
            'id': candidature.id,
            'candidat': f"{candidature.candidat.prenom} {candidature.candidat.nom}",
            'email': candidature.candidat.email,
            'details': analysis,
            'cv_path': candidature.cv.url if candidature.cv else None,
        }

    except json.JSONDecodeError as e:
        logger.error(f"Erreur JSON pour {candidature.id}: {str(e)}")
    except Exception as e:
        logger.error(f"Erreur traitement candidature {candidature.id}: {str(e)}")
    
    return None
@csrf_exempt
@require_POST
@csrf_exempt
@require_POST
def evaluate_candidates(request, annonce_id):
    try:
        # Vérification authentification
        user_id = request.session.get('user_id')
        if not user_id:
            return JsonResponse({'success': False, 'message': 'Authentification requise'}, status=401)

        # Récupération des objets
        recruteur = get_object_or_404(Recruteur, id=user_id)
        annonce = get_object_or_404(Annonce, id=annonce_id, recruteur=recruteur)
        candidatures = Candidature.objects.filter(annonce=annonce).select_related('candidat')

        if not candidatures.exists():
            return JsonResponse({'success': False, 'message': 'Aucune candidature disponible'})

        # Calcul des coefficients de pondération totaux
        total_scores = (
            annonce.experience_score + 
            annonce.niveau_etude_score + 
            annonce.lieu_score + 
            annonce.langue_score + 
            annonce.permis_score
        )
        
        # Normalisation des coefficients
        WEIGHTS = {
            'experience': annonce.experience_score / total_scores,
            'education': annonce.niveau_etude_score / total_scores,
            'lieu': annonce.lieu_score / total_scores,
            'langue': annonce.langue_score / total_scores,
            'permis': annonce.permis_score / total_scores
        }

        # Prompt spécialisé avec focus sur les critères pondérés
        system_prompt = f"""
Vous êtes un expert RH senior spécialisé dans l'analyse des candidatures.
Analysez ce CV pour le poste suivant en accordant une importance particulière aux critères suivants:

POSTE À POURVOIR:
- Métier: {annonce.metier}
- Expérience requise: {annonce.get_experience_display()} (Importance: {annonce.experience_score}%)
- Niveau d'étude: {annonce.get_niveau_etude_display()} (Importance: {annonce.niveau_etude_score}%)
- Lieu: {annonce.lieu} (Type: {annonce.get_type_lieu_display()}, Importance: {annonce.lieu_score}%)
- Langue requise: {annonce.langue_requise} (Importance: {annonce.langue_score}%)
- Permis requis: {annonce.permis_requis} (Importance: {annonce.permis_score}%)

INSTRUCTIONS:
1. Analysez chaque critère selon son importance relative
2. Donnez un score pour chaque critère (0-100)
3. Fournissez une justification pour chaque score
4. Répondez en français

FORMAT DE RÉPONSE REQUIS (JSON):
{{
  "metier_match": {{
    "score": int (0-100),
    "points_forts": "texte",
    "points_faibles": "texte"
  }},
  "experience_match": {{
    "score": int (0-100),
    "points_forts": ["liste"],
    "points_faibles": ["liste"],
    "duree_totale": "X années",
    "postes_pertinents": [
      {{
        "poste": "titre",
        "duree": "durée",
        "pertinence": "description"
      }}
    ]
  }},
  "education_match": {{
    "score": int (0-100),
    "points_forts": "texte",
    "points_faibles": "texte"
  }},
  "lieu_match": {{
    "score": int (0-100),
    "compatibilite": "texte"
  }},
  "langue_match": {{
    "score": int (0-100),
    "niveau": "texte",
    "langues_maitrisees": ["liste"]
  }},
  "permis_match": {{
    "score": int (0-100),
    "compatibilite": "texte"
  }}
}}
"""

        def calculate_weighted_score(analysis):
            """Calcule un score pondéré basé sur les coefficients de l'annonce"""
            try:
                weighted_score = (
                    analysis['experience_match']['score'] * WEIGHTS['experience'] +
                    analysis['education_match']['score'] * WEIGHTS['education'] +
                    analysis.get('lieu_match', {}).get('score', 0) * WEIGHTS['lieu'] +
                    analysis.get('langue_match', {}).get('score', 0) * WEIGHTS['langue'] +
                    analysis.get('permis_match', {}).get('score', 0) * WEIGHTS['permis']
                )
                return int(weighted_score)
            except KeyError as e:
                logger.error(f"Erreur calcul score pondéré: {str(e)}")
                return 0

        # Traitement parallèle des candidatures
        results = []
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as executor:
            futures = {
                executor.submit(process_candidature, cand, system_prompt): cand.id 
                for cand in candidatures
            }
            
            for future in concurrent.futures.as_completed(futures):
                result = future.result()
                if result:
                    # Calcul du score pondéré
                    result['weighted_score'] = calculate_weighted_score(result['details'])
                    results.append(result)

        # Tri par score pondéré (décroissant)
        results.sort(key=lambda x: x['weighted_score'], reverse=True)

        # Génération des statistiques
        if results:
            average_score = sum(r['weighted_score'] for r in results) / len(results)
            stats = {
                'total_candidats': len(candidatures),
                'traites': len(results),
                'top_score': results[0]['weighted_score'] if results else 0,
                'average_score': average_score,
                'meilleurs_candidats': [
                    {
                        'id': r['id'],
                        'nom': r['candidat'],
                        'score': r['weighted_score'],
                        'experience_score': r['details']['experience_match']['score']
                    } for r in results[:5]
                ],
                'distribution_scores': {
                    '91-100': len([r for r in results if r['weighted_score'] >= 90]),
                    '81-90': len([r for r in results if 80 < r['weighted_score'] <= 90]),
                    '71-80': len([r for r in results if 70 < r['weighted_score'] <= 80]),
                    '≤70': len([r for r in results if r['weighted_score'] <= 70])
                }
            }
        else:
            stats = {'message': 'Aucun résultat valide'}

        return JsonResponse({
            'success': True,
            'stats': stats,
            'results': [{
                'id': r['id'],
                'candidat': r['candidat'],
                'email': r['email'],
                'score': r['weighted_score'],
                'details': r['details'],
                'cv_path': r['cv_path'],
                'experience_score': r['details']['experience_match']['score'],
                'experience_details': r['details']['experience_match']
            } for r in results],
            'weights': WEIGHTS,
            'annonce_info': {
                'metier': annonce.metier,
                'experience_requise': annonce.get_experience_display(),
                'niveau_etude': annonce.get_niveau_etude_display(),
                'lieu': annonce.lieu,
                'langue_requise': annonce.langue_requise,
                'permis_requis': annonce.permis_requis
            }
        })

    except Exception as e:
        logger.critical(f"Erreur globale: {str(e)}", exc_info=True)
        return JsonResponse({
            'success': False,
            'message': 'Erreur serveur interne',
            'error': str(e)
        }, status=500)