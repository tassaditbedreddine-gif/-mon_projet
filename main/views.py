from django.shortcuts import render,redirect
from django.core.validators import validate_email
from django.contrib.auth.models import User 
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login ,logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User  # Assurez-vous que User est importé
from .models import Recruteur 
from .models import Candidat
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.contrib.auth.hashers import make_password
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User  # Assurez-vous que User est importé

from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.shortcuts import render, redirect

from django.contrib.auth.hashers import check_password
from django.shortcuts import render, redirect
from .models import Recruteur, Candidat  # Assure-toi d'importer tes modèles
def accueil(request):
    return render(request, 'main/accueil.html')
def first_step(request):
    return render(request, 'main/firststep.html')

def login(request):
    if request.method == "POST":
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role')  # Récupère le rôle sélectionné (recruteur ou candidat)

        if role == 'recruteur':
            user = Recruteur.objects.filter(email=email).first()  # Cherche un recruteur avec cet email
        else:
            user = Candidat.objects.filter(email=email).first()  # Cherche un candidat avec cet email

        if user:
            if check_password(password, user.password):  # Vérifie le hash du mot de passe
                request.session['user_id'] = user.id  # Enregistre l'ID utilisateur dans la session
                request.session['role'] = role  # Enregistre le rôle dans la session

                # Redirection vers le tableau de bord approprié
                if role == 'recruteur':
                    return redirect('recruteur:dashboardr')  # Redirige vers le tableau de bord recruteur
                else:
                    return redirect('candidat:dashboardc')  # Redirige vers le tableau de bord candidat
            else:
                return render(request, 'main/login.html', {'error': 'Mot de passe incorrect'})  # Message d'erreur
        else:
            return render(request, 'main/login.html', {'error': 'Aucun utilisateur trouvé avec cet email'})  # Message d'erreur

    return render(request, 'main/login.html')  # Si la méthode n'est pas POST, on affiche la page de login

def recruteur_view(request):
    error = False
    message = ""

    if request.method == "POST":
        name = request.POST.get('nom', None)
        prenom = request.POST.get('prenom', None)
        email = request.POST.get('email', None)
        entreprise = request.POST.get('entreprise', None)
        telephone = request.POST.get('telephone', None)
        password = request.POST.get('password', None)
        confirm_password = request.POST.get('confirm_password', None)

        # Validation de l'email
        try:
            validate_email(email)
        except ValidationError:
            error = True
            message = "L'email fourni est invalide."

        # Vérification des mots de passe
        if not error and password != confirm_password:
            error = True
            message = "Les mots de passe ne sont pas identiques."

        # Vérification si l'email existe déjà pour un recruteur
        if not error:
            recruteur = Recruteur.objects.filter(email=email).exists()
            if recruteur:
                error = True
                message = f"Un compte avec l'email {email} existe déjà."

        # Si aucune erreur, procéder à l'enregistrement dans la base de données
        if not error:
            password_hash = make_password(password)
            recruteur = Recruteur.objects.create(
                nom=name,
                prenom=prenom,
                email=email,
                entreprise=entreprise,
                telephone=telephone,
                password=password_hash
            )
            recruteur.save()
            message = "Votre compte a été créé avec succès !"

            # Rediriger vers la page de connexion après un succès
            return redirect('/login/?role=recruteur')

        # Mise à jour du contexte en cas d'erreur ou de succès
        context = {
            'error': error,
            'message': message
        }

        return render(request, 'main/recruteur.html', context)

    # Si la méthode n'est pas POST, afficher le formulaire sans message
    context = {
        'error': error,
        'message': message
    }

    return render(request, 'main/recruteur.html', context)

from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.shortcuts import render, redirect
from .models import Candidat  # Assurez-vous que le modèle Chercheur existe.

def chercheur_view(request):
    error = False
    message = ""

    if request.method == "POST":
        name = request.POST.get('nom', None)
        prenom = request.POST.get('prenom', None)
        email = request.POST.get('email', None)
        telephone = request.POST.get('telephone', None)
        password = request.POST.get('password', None)
        confirm_password = request.POST.get('confirm_password', None)

        # Validation de l'email
        try:
            validate_email(email)
        except ValidationError:
            error = True
            message = "L'email fourni est invalide."

        # Vérification des mots de passe
        if not error and password != confirm_password:
            error = True
            message = "Les mots de passe ne sont pas identiques."

        # Vérification si l'email existe déjà pour un chercheur
        if not error:
            chercheur = Candidat.objects.filter(email=email).exists()
            if chercheur:
                error = True
                message = f"Un compte avec l'email {email} existe déjà."

        # Si aucune erreur, procéder à l'enregistrement dans la base de données
        if not error:
            password_hash = make_password(password)
            chercheur = Candidat.objects.create(
                nom=name,
                prenom=prenom,
                email=email,
                telephone=telephone,
                password=password_hash
            )
            chercheur.save()
            message = "Votre compte a été créé avec succès !"

            # Rediriger vers la page de connexion après un succès
            return redirect('/login/?role=chercheur')

        # Mise à jour du contexte en cas d'erreur ou de succès
        context = {
            'error': error,
            'message': message
        }

        return render(request, 'main/chercheur.html', context)

    # Si la méthode n'est pas POST, afficher le formulaire sans message
    context = {
        'error': error,
        'message': message
    }

    return render(request, 'main/chercheur.html', context)



def rediriger_besoin(request):
    besoin = request.POST.get('besoin')
    
    if besoin == 'recrute':
        return redirect('recruteur')  
    elif besoin == 'cherche':
        return redirect('chercheur')  
    else:
        return redirect('accueil')  
    
def list_recruteurs(request):
    recruteurs = Recruteur.objects.all()
    return render(request, 'recruteurs_list.html', {'recruteurs': recruteurs})

def list_candidats(request):
    candidats = Candidat.objects.all()
    return render(request, 'candidats_list.html', {'candidats': candidats})
    
def off(request):
      return render(request, 'main/off.html')


def postuler(request):
     
     return render(request, 'main/postuler.html')


from recruteur.models import Annonce  # Importez le modèle Annonce

def postuler(request, annonce_id=None):
    # Récupérer l'annonce spécifique si un ID est fourni, sinon gérer le cas par défaut
    if annonce_id:
        annonce = Annonce.objects.get(id=annonce_id)
    else:
        # Ici, vous pouvez soit rediriger, soit afficher une annonce par défaut
        # Par exemple, récupérer la première annonce publiée
        annonce = Annonce.objects.filter(publie=True).first()
    
    if not annonce:
        # Gérer le cas où aucune annonce n'est trouvée
        return render(request, 'main/postuler.html', {'error': 'Aucune annonce trouvée'})
    
    context = {
        'annonce': annonce,
    }
    return render(request, 'main/postuler.html', context)
