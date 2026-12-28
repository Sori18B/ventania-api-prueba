from django.urls import path

from citas.views import CitasView, CitaView, HorariosView
from hola.views import HolaLentaView, HolaPrivadaView, HolaView, PruebitaView

urlpatterns = [
    path("hola/", HolaView.as_view()),
    path("hola/privado/", HolaPrivadaView.as_view()),
    path("hola/lento/", HolaLentaView.as_view()),
    path("pruebita/", PruebitaView.as_view()),
    path("citas/", CitasView.as_view()),
    path("citas/horarios/", HorariosView.as_view()),
    path("citas/<str:folio>/", CitaView.as_view()),
]
