from django.urls import path, include
from . import views 
from recruteur.views import off


urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('firststep/', views.first_step, name='firststep'),
    path('login/', views.login, name='login'),
    path('loginr/', views.login, name='loginr'),
    path('rediriger/', views.rediriger_besoin, name='rediriger_besoin'),
    path('recruteur/', views.recruteur_view, name='recruteur'),
    path('chercheur/', views.chercheur_view, name='chercheur'),
    path('candidat/', include('candidat.urls', namespace='candidat')),
    path('recruteur/', include('recruteur.urls', namespace='recruteur')),
    path('offres/', off, name='off'),
   
    path('postuler/', views.postuler, name='postuler'),
   
     path('postuler/<int:annonce_id>/', views.postuler, name='postuler'),
]