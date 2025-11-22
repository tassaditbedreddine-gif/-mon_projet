from django.db import models
from main.models import Candidat,Recruteur
# Create your models here.
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Experience(models.Model):
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='experiences')
    poste = models.CharField(max_length=100, verbose_name="Poste occupé")
    entreprise = models.CharField(max_length=100, verbose_name="Nom de l'entreprise")
    lieu = models.CharField(max_length=100, verbose_name="Lieu", blank=True, null=True)
    date_debut = models.DateField(verbose_name="Date de début")
    date_fin = models.DateField(verbose_name="Date de fin", blank=True, null=True)
    en_cours = models.BooleanField(default=False, verbose_name="J'y travaille actuellement")
    description = models.TextField(verbose_name="Description", blank=True, null=True)
    competences = models.TextField(verbose_name="Compétences acquises", blank=True, null=True)

    class Meta:
        ordering = ['-date_debut']
        verbose_name = "Expérience professionnelle"
        verbose_name_plural = "Expériences professionnelles"

    def __str__(self):
        return f"{self.poste} chez {self.entreprise}"
    

class Formation(models.Model):
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='formations')
    diplome = models.CharField(max_length=100, verbose_name="Diplôme obtenu")
    etablissement = models.CharField(max_length=100, verbose_name="Établissement")
    domaine_etude = models.CharField(max_length=100, verbose_name="Domaine d'étude", blank=True, null=True)
    date_debut = models.DateField(verbose_name="Date de début")
    date_fin = models.DateField(verbose_name="Date de fin", blank=True, null=True)
    en_cours = models.BooleanField(default=False, verbose_name="En cours")
    description = models.TextField(verbose_name="Description", blank=True, null=True)

    class Meta:
        ordering = ['-date_debut']
        verbose_name = "Formation académique"
        verbose_name_plural = "Formations académiques"

    def __str__(self):
        return f"{self.diplome} - {self.etablissement}"


  
class Competence(models.Model):
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='competences')
    nom = models.CharField(max_length=100, verbose_name="Nom de la compétence")
    niveau = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="Niveau (1-5)",
        default=3
    )
    categorie = models.CharField(max_length=50, choices=[
        ('programmation', 'Programmation'),
        ('design', 'Design & Graphisme'),
        ('marketing', 'Marketing Digital'),
        ('gestion', 'Gestion de projet'),
        ('bureautique', 'Bureautique'),
        ('langue', 'Langues étrangères'),
        ('leadership', 'Leadership'),
        ('communication', 'Communication'),
        ('analyse', 'Analyse de données'),
        ('commerce', 'Vente & Commerce'),
        ('sante', 'Santé & Médical'),
        ('enseignement', 'Enseignement'),
        ('ingenierie', 'Ingénierie'),
        ('autre', 'Autre')
    ], default='autre')

    class Meta:
        verbose_name = "Compétence"
        verbose_name_plural = "Compétences"

    def __str__(self):
        return f"{self.nom} ({self.get_niveau_etoiles()})"
    
    def get_niveau_etoiles(self):
        return '★' * self.niveau + '☆' * (5 - self.niveau)

class Langue(models.Model):
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='langues')
    nom = models.CharField(max_length=50, verbose_name="Langue")
    niveau = models.CharField(max_length=20, choices=[
        ('debutant', 'Débutant'),
        ('intermediaire', 'Intermédiaire'),
        ('courant', 'Courant'),
        ('bilingue', 'Bilingue')
    ], default='intermediaire')

    class Meta:
        verbose_name = "Langue"
        verbose_name_plural = "Langues"

    def __str__(self):
        return f"{self.nom} - {self.get_niveau_display()}"  
