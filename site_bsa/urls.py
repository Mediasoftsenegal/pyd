from django.urls import path

from . import views

urlpatterns = [
    path("", views.accueil, name="accueil"),
    path("agenda/", views.agenda, name="agenda"),
    path("activites/", views.activites, name="activites"),
    path("<slug:slug>/", views.page_detail, name="page"),
]
