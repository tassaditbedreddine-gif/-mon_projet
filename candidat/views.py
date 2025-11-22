from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from main.models import Candidat
from .models import Recruteur 

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from main.models import Candidat
from recruteur.models import Annonce

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import  Experience,Formation,Competence,Langue

def dashboardc(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    candidat = get_object_or_404(Candidat, id=user_id)

    if request.method == 'POST':
        try:
            # Gestion séparée du CV
            if 'cv' in request.FILES:
                # Supprimer l'ancien CV s'il existe
                if candidat.cv:
                    candidat.cv.delete()
                # Enregistrer le nouveau CV
                candidat.cv = request.FILES['cv']
                candidat.save()
                messages.success(request, 'Votre CV a été mis à jour avec succès.')
                return redirect('candidat:dashboardc')
            
            # Gestion des informations personnelles
            if 'nom' in request.POST:
                candidat.nom = request.POST.get('nom')
                candidat.prenom = request.POST.get('prenom')
                candidat.telephone = request.POST.get('telephone')
                candidat.email = request.POST.get('email')
                candidat.adresse = request.POST.get('adresse', '')
                candidat.sexe = request.POST.get('sexe')
                
                date_naissance = request.POST.get('date_naissance')
                if date_naissance:
                    candidat.date_naissance = date_naissance
                
                if 'photo_profil' in request.FILES:
                    # Supprimer l'ancienne photo si elle existe
                    if candidat.photo_profil:
                        candidat.photo_profil.delete()
                    candidat.photo_profil = request.FILES['photo_profil']
                
                candidat.save()
                messages.success(request, 'Vos informations ont été mises à jour avec succès.')
                return redirect('candidat:dashboardc')

            # Gestion des Formations
            formation_id = request.POST.get('formation_id')
            delete_formation = request.POST.get('delete_formation')
            
            if formation_id:
                try:
                    formation = Formation.objects.get(id=int(formation_id), candidat=candidat)
                    formation.diplome = request.POST.get('diplome')
                    formation.etablissement = request.POST.get('etablissement')
                    formation.domaine_etude = request.POST.get('domaine_etude', '')
                    formation.date_debut = request.POST.get('date_debut')
                    formation.en_cours = request.POST.get('en_cours') == 'on'
                    formation.date_fin = None if formation.en_cours else request.POST.get('date_fin')
                    formation.description = request.POST.get('description', '')
                    formation.save()
                    messages.success(request, 'Formation mise à jour avec succès.')
                except (ValueError, Formation.DoesNotExist):
                    messages.error(request, 'Formation introuvable')
            
            elif delete_formation:
                try:
                    formation = Formation.objects.get(id=int(delete_formation), candidat=candidat)
                    formation.delete()
                    messages.success(request, 'Formation supprimée avec succès.')
                except (ValueError, Formation.DoesNotExist):
                    messages.error(request, 'Formation introuvable')
            
            elif 'diplome' in request.POST:
                Formation.objects.create(
                    candidat=candidat,
                    diplome=request.POST.get('diplome'),
                    etablissement=request.POST.get('etablissement'),
                    domaine_etude=request.POST.get('domaine_etude', ''),
                    date_debut=request.POST.get('date_debut'),
                    date_fin=None if request.POST.get('en_cours') == 'on' else request.POST.get('date_fin'),
                    en_cours=request.POST.get('en_cours') == 'on',
                    description=request.POST.get('description', '')
                )
                messages.success(request, 'Formation ajoutée avec succès.')

            # Gestion des Expériences
            experience_id = request.POST.get('experience_id')
            delete_experience = request.POST.get('delete_experience')
            
            if experience_id:
                try:
                    experience = Experience.objects.get(id=int(experience_id), candidat=candidat)
                    experience.poste = request.POST.get('poste')
                    experience.entreprise = request.POST.get('entreprise')
                    experience.lieu = request.POST.get('lieu', '')
                    experience.date_debut = request.POST.get('date_debut')
                    experience.en_cours = request.POST.get('en_cours') == 'on'
                    experience.date_fin = None if experience.en_cours else request.POST.get('date_fin')
                    experience.description = request.POST.get('description', '')
                    experience.save()
                    messages.success(request, 'Expérience mise à jour avec succès.')
                except (ValueError, Experience.DoesNotExist):
                    messages.error(request, 'Expérience introuvable')
            
            elif delete_experience:
                try:
                    experience = Experience.objects.get(id=int(delete_experience), candidat=candidat)
                    experience.delete()
                    messages.success(request, 'Expérience supprimée avec succès.')
                except (ValueError, Experience.DoesNotExist):
                    messages.error(request, 'Expérience introuvable')
            
            elif 'poste' in request.POST:
                Experience.objects.create(
                    candidat=candidat,
                    poste=request.POST.get('poste'),
                    entreprise=request.POST.get('entreprise'),
                    lieu=request.POST.get('lieu', ''),
                    date_debut=request.POST.get('date_debut'),
                    date_fin=None if request.POST.get('en_cours') == 'on' else request.POST.get('date_fin'),
                    en_cours=request.POST.get('en_cours') == 'on',
                    description=request.POST.get('description', '')
                )
                messages.success(request, 'Expérience ajoutée avec succès.')

            # Gestion des Compétences
            competence_id = request.POST.get('competence_id')
            delete_competence = request.POST.get('delete_competence')
            
            if competence_id:
                try:
                    competence = Competence.objects.get(id=int(competence_id), candidat=candidat)
                    competence.nom = request.POST.get('nom_competence')
                    competence.niveau = request.POST.get('niveau')
                    competence.categorie = request.POST.get('categorie')
                    competence.save()
                    messages.success(request, 'Compétence mise à jour avec succès.')
                except (ValueError, Competence.DoesNotExist):
                    messages.error(request, 'Compétence introuvable')
            
            elif delete_competence:
                try:
                    competence = Competence.objects.get(id=int(delete_competence), candidat=candidat)
                    competence.delete()
                    messages.success(request, 'Compétence supprimée avec succès.')
                except (ValueError, Competence.DoesNotExist):
                    messages.error(request, 'Compétence introuvable')
            
            elif 'nom_competence' in request.POST:
                Competence.objects.create(
                    candidat=candidat,
                    nom=request.POST.get('nom_competence'),
                    niveau=request.POST.get('niveau'),
                    categorie=request.POST.get('categorie')
                )
                messages.success(request, 'Compétence ajoutée avec succès.')

            # Gestion des Langues
            langue_id = request.POST.get('langue_id')
            delete_langue = request.POST.get('delete_langue')
            
            if langue_id:
                try:
                    langue = Langue.objects.get(id=int(langue_id), candidat=candidat)
                    langue.nom = request.POST.get('nom_langue')
                    langue.niveau = request.POST.get('niveau_langue')
                    langue.save()
                    messages.success(request, 'Langue mise à jour avec succès.')
                except (ValueError, Langue.DoesNotExist):
                    messages.error(request, 'Langue introuvable')
            
            elif delete_langue:
                try:
                    langue = Langue.objects.get(id=int(delete_langue), candidat=candidat)
                    langue.delete()
                    messages.success(request, 'Langue supprimée avec succès.')
                except (ValueError, Langue.DoesNotExist):
                    messages.error(request, 'Langue introuvable')
            
            elif 'nom_langue' in request.POST:
                Langue.objects.create(
                    candidat=candidat,
                    nom=request.POST.get('nom_langue'),
                    niveau=request.POST.get('niveau_langue')
                )
                messages.success(request, 'Langue ajoutée avec succès.')

            return redirect('candidat:dashboardc')

        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')

    context = {
        'candidat': candidat,
        'formations': candidat.formations.all().order_by('-date_debut'),
        'experiences': candidat.experiences.all().order_by('-date_debut'),
        'competences': candidat.competences.all().order_by('-niveau'),
        'langues': candidat.langues.all().order_by('nom'),
        'categorie_choices': Competence._meta.get_field('categorie').choices
    }
    return render(request, 'candidat/dash_condidat.html', context)
from django.http import JsonResponse


from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST


@csrf_protect
@require_POST
@login_required
def delete_cv(request):
    user_id = request.session.get('user_id')
    candidat = get_object_or_404(Candidat, id=user_id)
    
    try:
        if candidat.cv:
            candidat.cv.delete()
            candidat.cv = None
            candidat.cv_upload_date = None
            candidat.save()
            return JsonResponse({'success': True, 'message': 'CV supprimé avec succès'})
        
        return JsonResponse({'success': False, 'message': 'Aucun CV à supprimer'}, status=400)
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)
    
from django.shortcuts import render


def offr(request):
    return render(request, 'candidat/offresc.html')



from django.shortcuts import render, get_object_or_404
from recruteur.models import Annonce
from main.models import Candidat


def detail(request, annonce_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    candidat = get_object_or_404(Candidat, id=user_id)
    annonce = get_object_or_404(Annonce, id=annonce_id)
    
    # Vérifier si l'annonce est nouvelle (moins de 7 jours)
    annonce.is_new = (timezone.now() - annonce.date_creation).days < 7
    
    return render(request, 'candidat/detail.html', {
        'annonce': annonce,
        'candidat': candidat
    })
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

def update_preferences(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    candidat = get_object_or_404(Candidat, id=user_id)

    if request.method == 'POST':
        try:
            # Mettre à jour les préférences
            candidat.metier_prefere = request.POST.get('metier')
            candidat.lieu_prefere = request.POST.get('lieu')
            candidat.niveau_poste_prefere = request.POST.get('niveau_poste')
            candidat.type_activite_prefere = request.POST.get('type_activite')
            candidat.niveau_etude_prefere = request.POST.get('niveau_etude')
            
            candidat.save()
            messages.success(request, 'Vos préférences ont été mises à jour avec succès.')
            return redirect('candidat:dashboardc')
            
        except Exception as e:
            messages.error(request, f'Une erreur est survenue lors de la mise à jour des préférences: {str(e)}')
            return redirect('candidat:dashboardc')

    # Si la méthode n'est pas POST, on redirige vers le dashboard
    return redirect('candidat:dashboardc')


from django.views.generic.edit import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from .models import Experience

class ExperienceCreateView(CreateView):
    model = Experience
    fields = ['poste', 'entreprise', 'lieu', 'date_debut', 'date_fin', 'en_cours', 'description', 'competences']
    template_name = 'candidat/experience_form.html'
    
    def form_valid(self, form):
        form.instance.candidat = self.request.user.candidat
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('candidat:dashboardc')

class ExperienceUpdateView(UpdateView):
    model = Experience
    fields = ['poste', 'entreprise', 'lieu', 'date_debut', 'date_fin', 'en_cours', 'description', 'competences']
    template_name = 'candidat/experience_form.html'
    
    def get_success_url(self):
        return reverse_lazy('candidat:dashboardc')

class ExperienceDeleteView(DeleteView):
    model = Experience
    template_name = 'candidat/experience_confirm_delete.html'
    
    def get_success_url(self):
        return reverse_lazy('candidat:dashboardc')
    

from recruteur.models import Candidature
from django.utils import timezone

def postuler(request, annonce_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    candidat = get_object_or_404(Candidat, id=user_id)
    annonce = get_object_or_404(Annonce, id=annonce_id)

    # Vérifier si le candidat a déjà postulé
    if Candidature.objects.filter(annonce=annonce, candidat=candidat).exists():
        messages.warning(request, "Vous avez déjà postulé à cette offre.")
        return redirect('candidat:detail', annonce_id=annonce_id)

    # Créer la candidature avec le recruteur
    Candidature.objects.create(
        annonce=annonce,
        candidat=candidat,
        recruteur=annonce.recruteur,  # Ajout du recruteur
        
        statut='en_attente'
    )

    messages.success(request, "Votre candidature a bien été envoyée !")
    return redirect('candidat:detail', annonce_id=annonce_id)


def mes_candidatures(request):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    candidat = get_object_or_404(Candidat, id=user_id)
    candidatures = candidat.candidatures.all().order_by('-date_postulation')
    
    # Ajout des compteurs par statut pour les statistiques
    candidatures_en_cours = candidatures.filter(statut__in=['en_attente', 'en_revue'])
    candidatures_acceptees = candidatures.filter(statut='acceptee')

    context = {
        'candidat': candidat,
        'candidatures': candidatures,
        'candidatures_en_cours': candidatures_en_cours,
        'candidatures_acceptees': candidatures_acceptees,
    }
    return render(request, 'candidat/mes_candidatures.html', context)