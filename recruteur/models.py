from django.db import models
from main.models import Recruteur, Candidat  # Assurez-vous que ces modèles existent dans main.models

from django.db import models
from main.models import Recruteur, Candidat  # Assurez-vous que ces modèles existent dans main.models

class Annonce(models.Model):
    # Informations de base
    recruteur = models.ForeignKey(
        Recruteur,  # Référence directe au modèle importé
        on_delete=models.CASCADE,
        related_name='annonces'
    )
    titre = models.CharField(max_length=200)
    metier = models.CharField(max_length=100)
    
    # Localisation
    lieu = models.CharField(max_length=100)
    TYPE_LIEU_CHOICES = [
        ('sur-site', 'Sur Site'),
        ('hybride', 'Hybride'),
        ('a-distance', 'À distance'),
    ]
    type_lieu = models.CharField(max_length=20, choices=TYPE_LIEU_CHOICES)
    lieu_score = models.PositiveSmallIntegerField(
        default=50,
        verbose_name="Score du lieu (0-100)",
        help_text="Importance du lieu de travail pour ce poste (0-100)"
    )
    
    # Expérience et niveau
    EXPERIENCE_CHOICES = [
        ('a', 'moins d\'un an'),
        ('b', '1 à 2 ans'),
        ('c', '3 à 5 ans'),
        ('d', '6 à 10 ans'),
        ('e', 'plus de 10 ans'),
    ]
    experience = models.CharField(max_length=1, choices=EXPERIENCE_CHOICES)
    experience_score = models.PositiveSmallIntegerField(
        default=50,
        verbose_name="Score d'expérience (0-100)",
        help_text="Importance de l'expérience pour ce poste (0-100)"
    )
    
    NIVEAU_POSTE_CHOICES = [
        ('1', 'Débutant/junior'),
        ('2', 'Responsable d\'équipe'),
        ('3', 'Cadre dirigeant'),
        ('4', 'Stagiaire, Etudiant'),
        ('5', 'Manager'),
        ('6', 'Expérimenté'),
    ]
    niveau_poste = models.CharField(max_length=1, choices=NIVEAU_POSTE_CHOICES)
    
    NIVEAU_ETUDE_CHOICES = [
        ('s', 'Niveau secondaire'),
        ('t', 'Niveau terminal'),
        ('l', 'Licence (Lmd), Bac+3'),
        ('m1', 'Master, Bac+4'),
        ('m2', 'Master 2, Bac+5'),
        ('d', 'Doctorat, Bac+6'),
        ('n', 'Non diplômé'),
        ('u', 'Universitaire sans diplôme'),
    ]
    niveau_etude = models.CharField(max_length=2, choices=NIVEAU_ETUDE_CHOICES)
    niveau_etude_score = models.PositiveSmallIntegerField(
        default=50,
        verbose_name="Score d'étude (0-100)",
        help_text="Importance du niveau d'étude pour ce poste (0-100)"
    )
    
    # Contrat et description
    TYPE_CONTRAT_CHOICES = [
        ('CDI', 'CDI'),
        ('CDD', 'CDD ou Mission'),
        ('Stage', 'Stage - Temps Partiel'),
        ('indépendant', 'Indépendant/saisonnier'),
        ('Consultant', 'Consultant'),
        ('emploie', 'Pré-emploi'),
    ]
    type_contrat = models.CharField(max_length=20, choices=TYPE_CONTRAT_CHOICES)
    
    nombre_postes = models.PositiveIntegerField(default=1)
    description = models.TextField()
    
    # Préférences
    PERMIS_CHOICES = [
        ('Aucun', 'Aucun permis requis'),
        ('Permis B', 'Permis B (Voiture)'),
        ('Permis C', 'Permis C (Poids lourd)'),
        ('Permis D', 'Permis D (Transport en commun)'),
        ('Permis EB', 'Permis EB (Remorque)'),
        ('Permis moto', 'Permis moto'),
    ]
    permis_requis = models.CharField(
        max_length=20,
        choices=PERMIS_CHOICES,
        default='Aucun',
        verbose_name="Permis demandé"
    )
    permis_score = models.PositiveSmallIntegerField(
        default=50,
        verbose_name="Score du permis (0-100)",
        help_text="Importance du permis pour ce poste (0-100)"
    )
    
    LANGUE_CHOICES = [
        ('Français', 'Français'),
        ('Anglais', 'Anglais'),
        ('Français et Anglais', 'Français et Anglais'),
        ('Allemand', 'Allemand'),
        ('Espagnol', 'Espagnol'),
        ('Autre', 'Autre langue'),
    ]
    langue_requise = models.CharField(
        max_length=20,
        choices=LANGUE_CHOICES,
        default='Français',
        verbose_name="Langue requise"
    )
    langue_score = models.PositiveSmallIntegerField(
        default=50,
        verbose_name="Score de la langue (0-100)",
        help_text="Importance de la langue pour ce poste (0-100)"
    )
    
    # Options
    matching_ia = models.BooleanField(default=True)
    anonyme = models.BooleanField(default=False)
    
    # Métadonnées
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    publie = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Annonce"
        verbose_name_plural = "Annonces"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.titre} - {self.metier} ({self.lieu})"

    def clean(self):
        """Valide que les scores sont entre 0 et 100"""
        from django.core.exceptions import ValidationError
        score_fields = {
            'experience_score': "Le score d'expérience doit être entre 0 et 100",
            'niveau_etude_score': "Le score d'étude doit être entre 0 et 100",
            'lieu_score': "Le score du lieu doit être entre 0 et 100",
            'langue_score': "Le score de la langue doit être entre 0 et 100",
            'permis_score': "Le score du permis doit être entre 0 et 100"
        }
        
        for field, error_msg in score_fields.items():
            value = getattr(self, field)
            if value > 100 or value < 0:
                raise ValidationError({field: error_msg})

class Candidature(models.Model):
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('en_revue', 'En revue'),
        ('acceptee', 'Acceptée'),
        ('refusee', 'Refusée'),
    ]
    
    annonce = models.ForeignKey(Annonce, on_delete=models.CASCADE, related_name='candidatures')
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='candidatures')
    recruteur = models.ForeignKey(Recruteur, on_delete=models.CASCADE, related_name='candidatures_recues')
    date_postulation = models.DateTimeField(auto_now_add=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    score = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        verbose_name="Score de compatibilité (0-100)",
        help_text="Score calculé par l'algorithme de matching"
    )
    
    preferences = models.JSONField(
        null=True,
        blank=True,
        verbose_name="Préférences du candidat",
        help_text="Préférences et critères du candidat"
    )
    
    
    @property
    def cv(self):
        return self.candidat.cv
    
    lettre_motivation = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('annonce', 'candidat')
        ordering = ['-date_postulation']

    def save(self, *args, **kwargs):
        if not self.recruteur_id:
            self.recruteur = self.annonce.recruteur
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.candidat} - {self.annonce}"