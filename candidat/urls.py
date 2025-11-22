# Dans urls.py de l'application 'candidat'

from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from recruteur.views import offresc
app_name = 'candidat'  # Si vous utilisez un namespace

urlpatterns = [
    path('dashboardc/', views.dashboardc, name='dashboardc'),
 path('delete_cv/', views.delete_cv, name='delete_cv'),
  path('update_preferences/', views.update_preferences, name='update_preferences'), 

  path('offresc/',offresc, name='offresc'),
 
   path('detail/<int:annonce_id>/', views.detail, name='detail'),
   path('postuler/<int:annonce_id>/', views.postuler, name='postuler'),
    path('mes_candidatures/', views.mes_candidatures, name='mes_candidatures'),

]
if settings.DEBUG:
  urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    
