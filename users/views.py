from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages

from .forms import RegistrationForm


def register_view(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            messages.success(request, "Регистрация успешно завершена!")

            return redirect("home")
    else:
        form = RegistrationForm()

    return render(request, "users/register.html", {"form": form})
