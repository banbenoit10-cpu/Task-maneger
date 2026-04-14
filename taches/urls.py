from django.urls import path
from . import views

urlpatterns = [
    path('', views.liste_taches, name="liste_taches"),
    path('login/', views.user_login, name="login"),
    path('logout/', views.user_logout, name="logout"),
    path('register/', views.register, name="register"),
    path('ajouter/', views.ajouter_tache, name="ajouter_tache"),
    path('supprimer/<int:id>/', views.supprimer_tache, name="supprimer_tache"),
    path('profil/', views.profil, name="profil"),

    # API JSON (utilisée par React)
    path('api/taches/', views.api_taches, name="api_taches"),
    path('api/taches/ajouter/', views.api_ajouter_tache, name="api_ajouter_tache"),
    path('api/taches/supprimer/<int:id>/', views.api_supprimer_tache, name="api_supprimer_tache"),
    path('api/taches/completer/<int:id>/', views.api_completer_tache, name="api_completer_tache"),
    path('api/taches/statut/<int:id>/', views.api_changer_statut, name="api_changer_statut"),
    path('api/taches/modifier/<int:id>/', views.api_modifier_tache, name="api_modifier_tache"),
    path('api/stats/', views.api_stats, name="api_stats"),
    path('api/auth/status/', views.api_auth_status, name="api_auth_status"),
]
