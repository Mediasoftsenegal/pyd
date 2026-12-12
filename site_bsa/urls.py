from django.urls import path

from . import views

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("agenda/", views.agenda, name="agenda"),
    path("activites/", views.activites, name="activites"),
    path("videos/", views.videos, name="videos"),
    path("comptes-rendus/<slug:slug>/", views.compte_rendu, name="compte_rendu"),
    path("confidentialite/", views.legale, {"doc": "confidentialite"}, name="confidentialite"),
    path("conditions-generales/", views.legale, {"doc": "conditions"}, name="conditions"),
    path("<slug:slug>/", views.page_detail, name="page"),
]
