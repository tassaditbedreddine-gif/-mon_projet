from django.urls import path
from . import views

app_name = 'recruteur'

urlpatterns = [
    # Tableau de bord et paramètres
    path('dashboardr/', views.dashboardr, name='dashboardr'),
    path('parametre/', views.parametre, name='parametre'),
    
    # Gestion des annonces
    path('annonces/', views.annonces, name='annonces'),
    path('annonces/<int:annonce_id>/', views.detail_annonce, name='detail_annonce'),
    path('annonces/modifier/<int:annonce_id>/', views.modifier_annonce, name='modifier_annonce'),
    path('supprimer_annonce/<int:annonce_id>/', views.supprimer_annonce, name='supprimer_annonce'),
    
    # Publication d'annonces
    path('poste/', views.poste, name='poste'),
    path('postee/', views.postee, name='postee'),
    path('posteee/', views.posteee, name='posteee'),
    path('publier_annonce/', views.publier_annonce, name='publier_annonce'),
    
path('candidatures/<int:candidature_id>/', views.detail_candidature, name='detail_candidature'),
path('annonces/<int:annonce_id>/', views.detail_annonce, name='detail_annonce'),
path('evaluate_candidates/<int:annonce_id>/', views.evaluate_candidates, name='evaluate_candidates'),

    
   
    path('offres/', views.off, name='off'),
    path('offresc/', views.offresc, name='offresc'),
   
]