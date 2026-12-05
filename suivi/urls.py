from django.urls import path

from . import views

urlpatterns = [
    path("", views.tableau_de_bord, name="tableau_de_bord"),
    path("qr.svg", views.qr_svg, name="qr_svg"),
]
