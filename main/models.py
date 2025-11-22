from django.db import models

class Recruteur(models.Model):
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=15)
    email = models.EmailField(max_length=100, unique=True)
    entreprise = models.CharField(max_length=100)
    password = models.CharField(max_length=255)
    photo_profil = models.ImageField(upload_to='recruteurs/photos/', blank=True, null=True)

    def __str__(self):
        return f"{self.prenom} {self.nom}"

from django.db import models

class Candidat(models.Model):
    SEXE_CHOICES = [
        ('homme', 'Homme'),
        ('femme', 'Femme'),
    ]

    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=15)
    email = models.EmailField(max_length=100, unique=True)
    password = models.CharField(max_length=255)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    sexe = models.CharField(max_length=10, choices=SEXE_CHOICES, blank=True, null=True)
    date_naissance = models.DateField(blank=True, null=True)
    photo_profil = models.ImageField(upload_to='candidats/photos/', blank=True, null=True)
    cv = models.FileField(upload_to='candidats/cv/', blank=True, null=True)
    # Préférences de recherche
    metier_prefere = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        verbose_name="Métier préféré"
    )
    lieu_prefere = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        verbose_name="Lieu préféré"
    )
    niveau_poste_prefere = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        verbose_name="Niveau de poste préféré"
    )
    type_activite_prefere = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        verbose_name="Type d'activité préféré",
        choices=[
            ('sur-site', 'Sur Site'),
            ('hybride', 'Hybride'),
            ('a-distance', 'À Distance')
        ]
    )
    niveau_etude_prefere = models.CharField(
        max_length=100, 
        blank=True, 
        null=True,
        verbose_name="Niveau d'étude préféré"
    )

    @property
    def cv_filename(self):
        if self.cv:
            return self.cv.name.split('/')[-1]
        return None

    def __str__(self):
        return f"{self.prenom} {self.nom}"