from django.urls import path

from hola.views import HolaLentaView, HolaPrivadaView, HolaView, PruebitaView

urlpatterns = [
    path("hola/", HolaView.as_view()),
    path("hola/privado/", HolaPrivadaView.as_view()),
    path("hola/lento/", HolaLentaView.as_view()),
    path("pruebita/", PruebitaView.as_view()),
]
