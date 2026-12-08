from django.urls import path, re_path
from . import views

urlpatterns = [
    path('', views.index, name="index"),
    path('info', views.info, name="info"),
    path('despre', views.despre, name="despre"),
    path('istoric', views.istoric, name="istoric"),
    path('log', views.log, name="log"),
    path('interzis', views.interzis, name="interzis"),
    path('adauga_ceas', views.adauga_ceas, name="adauga_ceas"),
    re_path(r'^accesare(?P<id>\d+)$', views.accesare, name="accesare"),
    path('produse', views.in_lucru, name="produse"),
    path('branduri', views.in_lucru, name="branduri"),
    path('service', views.in_lucru, name="service"),
    path('contact', views.in_lucru, name="contact"),
    path('cos_virtual', views.in_lucru, name="cos_virtual"),
]