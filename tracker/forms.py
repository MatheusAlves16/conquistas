from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import IgnoredGame


class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=150, required=True, label="Nome")
    email = forms.EmailField(required=True, label="E-mail")

    class Meta:
        model = User
        fields = ("first_name", "username", "email", "password1", "password2")


class SteamProfileForm(forms.Form):
    steam_id = forms.CharField(max_length=32, label="SteamID64", help_text="ID numérico de 17 dígitos. O perfil e os detalhes dos jogos precisam estar públicos.")

    def clean_steam_id(self):
        value = self.cleaned_data["steam_id"].strip()
        if not value.isdigit() or len(value) != 17:
            raise forms.ValidationError("Informe um SteamID64 numérico com 17 dígitos.")
        return value


class IgnoredGameForm(forms.ModelForm):
    class Meta:
        model = IgnoredGame
        fields = ("app_id", "name")
        labels = {"app_id": "AppID do jogo", "name": "Nome do jogo"}
