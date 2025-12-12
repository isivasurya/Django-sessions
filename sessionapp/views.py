from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
import requests
from .models import *
# Create your views here.

def userlogin(request):
    if request.method=="POST":
        username=request.POST['username']
        password=request.POST['password']
        user=authenticate(request,username=username,password=password)
        if user is not None:
            login(request,user)
            request.session['username']=username
            return redirect("home")
        else:
            return render(request, "login.html", {"error": "Invalid credentials"})
    return render(request,"login.html")

def userlogout(request):
    logout(request)
    request.session.flush()
    return redirect("userlogin")

@login_required(login_url='userlogin')
def home(request):
    if not Products.objects.exists():
        try:
            response = requests.get('https://fakestoreapi.com/products', timeout=5)
            response.raise_for_status()
            data = response.json()
            for item in data:
                Products.objects.get_or_create(
                    title=item['title'],
                    defaults={
                        'description': item['description'],
                        'price': item['price'],
                        'image_url': item['image']
                    }
                )
        except requests.RequestException:
            pass
    product = Products.objects.all()
    username = request.session.get("username", "Guest")
    return render(request, "home.html", {"username": username, "product": product})




@login_required(login_url='userlogin')
def product(request, pid):
    product = Products.objects.get(id=pid)
    recently_viewed_products=None

    if 'recently_viewed' not in request.session:
        request.session['recently_viewed'] = []

    if pid in request.session['recently_viewed']:
        request.session['recently_viewed'].remove(pid)

    request.session['recently_viewed'].insert(0, pid)

    if len(request.session['recently_viewed']) > 5:
        request.session['recently_viewed'].pop()

    request.session.modified = True

    recently_viewed_ids = [p for p in request.session['recently_viewed'] if p != pid]

    recently_viewed_products = list(Products.objects.filter(id__in=recently_viewed_ids).order_by("-id"))


    return render(request, "product.html", {"p": product, "recentviewdprod": recently_viewed_products})


       # if 'recently_viewed' not in request.session:
    #     request.session['recently_viewed'] = []

    # if pid in request.session['recently_viewed']:
    #     request.session['recently_viewed'].remove(pid)

    # request.session['recently_viewed'].insert(0, pid)

    # request.session['recently_viewed'] = request.session['recently_viewed'][:5]

    # request.session.modified = True

    # recently_viewed_products = Products.objects.filter(id__in=request.session['recently_viewed'])