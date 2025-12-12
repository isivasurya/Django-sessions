from django.urls import path
from .views import *
urlpatterns = [
    path('', userlogin,name="userlogin"),
    path('home/',home,name="home"),
    path("logout/",userlogout,name="userlogout"),
    path("product/<int:pid>/",product,name="product")
]