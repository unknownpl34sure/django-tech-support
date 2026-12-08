from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm


class RegistrationForm(UserCreationForm):
    username = forms.CharField(max_length=20, label="Имя пользователя", help_text="")
    email = forms.EmailField(required=True, label="Электронная почта")
    password1 = forms.CharField(
        label="Пароль", widget=forms.PasswordInput, help_text=""
    )
    password2 = forms.CharField(
        label="Подтверждение пароля", widget=forms.PasswordInput, help_text=""
    )

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "Имя пользователя"}

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]

        if commit:
            user.save()

        return user

    def clean_username(self):
        username = self.cleaned_data["username"]

        if not username.replace("_", "").isalnum():
            raise forms.ValidationError(
                "Имя пользователя может содержать только буквы, цифры и символ _."
            )

        if len(username) > 20:
            raise forms.ValidationError(
                "Имя пользователя не должно превышать 30 символов."
            )

        return username
