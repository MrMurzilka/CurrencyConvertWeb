import requests
import os

from django.contrib.auth import authenticate, login
from django.contrib.auth.models import AnonymousUser
from django.shortcuts import render, redirect
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import UserForm, RegisterForm, LoginForm, ConvertForm
from .models import UserLastCurrency


# Create your views here.


def profile_page(request):
    info = UserLastCurrency.objects.get(user_id=request.user.id)
    context = { 'name': request.user.nickname,
                'email': request.user.email,
                'role': request.user.role,
                'fcurrency': info.currencyfrom,
                'scurrency': info.currencyto,
                'amount': info.amount,
                }
    return render(request, 'profile.html', context)

def home_page(request):
    if request.user == AnonymousUser():
        return render(request, 'main.html')

    context = {'form': ConvertForm}
    if request.method == 'POST':
        form = ConvertForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            base_url = "https://api.apilayer.com/exchangerates_data/convert"
            headers = {"apikey": os.getenv('API_KEY')}
            params = {
                'to': data['scurrency'],
                'from': data['fcurrency'],
                'amount': data['amount']
            }
            try:
                response = requests.get(base_url, headers=headers, params=params)
                response.raise_for_status()
                api_result = response.json()
                result_value = api_result.get('result')
                if result_value is not None:
                    context['result'] = round(result_value, 2)
                    UserLastCurrency.objects.update_or_create(
                        user=request.user,
                        defaults={
                            'currencyfrom': data['fcurrency'],
                            'currencyto': data ['scurrency'],
                            'amount': data['amount']
                        }
                    )
                else:
                    context['error'] = 'API did not return a result.'
            except requests.exceptions.RequestException as e:
                context['error'] = f'API Error: Could not retrieve data. Please try again later.'
        context['form'] = form
    return render(request, 'main.html', context)

def login_page(request):
    form = LoginForm(request.POST or None)
    context = {
        "form": form
    }
    next_ = request.GET.get('next')
    next_post = request.POST.get('next')
    redirect_path = next_ or next_post or None
    if form.is_valid():
        email = form.cleaned_data.get("email")
        password = form.cleaned_data.get("password")
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            try:
                del request.session['guest_email_id']
            except:
                pass
            if url_has_allowed_host_and_scheme(redirect_path, request.get_host()):
                return redirect(redirect_path)
            else:
                return redirect("/")
    return render(request, "login.html", context)

def register_page(request):
    form = RegisterForm(request.POST or None)
    context = {
        "form": form
    }
    if form.is_valid():
        form.save()
        return redirect('/login')
    return render(request, "register.html", context)

def index(request):
    userform = UserForm()
    return render(request, "index.html", {"form": userform})