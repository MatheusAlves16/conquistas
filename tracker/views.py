from urllib.parse import urlencode

import requests
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import IgnoredGameForm, SignUpForm, SteamProfileForm
from .models import DailySuggestion, IgnoredGame, SteamProfile
from .steam import SteamAPIError, get_persona_name, suggest_achievements


def home(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "tracker/home.html")


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("dashboard")
    return render(request, "tracker/signup.html", {"form": form})


def steam_login(request):
    callback = request.build_absolute_uri(reverse("steam_callback"))
    params = {
        "openid.ns": "http://specs.openid.net/auth/2.0",
        "openid.mode": "checkid_setup",
        "openid.return_to": callback,
        "openid.realm": f"{request.scheme}://{request.get_host()}/",
        "openid.identity": "http://specs.openid.net/auth/2.0/identifier_select",
        "openid.claimed_id": "http://specs.openid.net/auth/2.0/identifier_select",
    }
    return redirect("https://steamcommunity.com/openid/login?" + urlencode(params))


def steam_callback(request):
    claimed_id = request.GET.get("openid.claimed_id", "")
    prefix = "https://steamcommunity.com/openid/id/"
    steam_id = claimed_id[len(prefix):] if claimed_id.startswith(prefix) else ""
    if not steam_id.isdigit() or len(steam_id) != 17:
        return HttpResponseBadRequest("Resposta de autenticação Steam inválida.")
    verification = request.GET.copy()
    verification["openid.mode"] = "check_authentication"
    try:
        response = requests.post("https://steamcommunity.com/openid/login", data=verification, timeout=15)
        response.raise_for_status()
    except requests.RequestException:
        messages.error(request, "Não foi possível confirmar o login com a Steam. Tente novamente.")
        return redirect("home")
    if "is_valid:true" not in response.text:
        return HttpResponseBadRequest("A Steam não confirmou este login.")
    profile = SteamProfile.objects.filter(steam_id=steam_id).select_related("user").first()
    if profile:
        user = profile.user
    else:
        user, _ = User.objects.get_or_create(username=f"steam_{steam_id}")
        if not user.has_usable_password():
            user.set_unusable_password()
            user.save(update_fields=("password",))
        SteamProfile.objects.get_or_create(user=user, defaults={"steam_id": steam_id})
    if not user.first_name:
        name = get_persona_name(steam_id)
        if name:
            user.first_name = name[:150]
            user.save(update_fields=("first_name",))
    login(request, user)
    return redirect("dashboard")


@login_required
def dashboard(request):
    profile = SteamProfile.objects.filter(user=request.user).first()
    profile_form = SteamProfileForm(initial={"steam_id": profile.steam_id} if profile else None)
    game_form = IgnoredGameForm()
    today = DailySuggestion.objects.filter(user=request.user, date=timezone.localdate()).first()
    return render(request, "tracker/dashboard.html", {
        "profile": profile,
        "profile_form": profile_form,
        "game_form": game_form,
        "ignored_games": request.user.ignored_games.all(),
        "suggestion": today,
    })


@login_required
@require_POST
def save_steam_profile(request):
    form = SteamProfileForm(request.POST)
    if form.is_valid():
        profile, _ = SteamProfile.objects.get_or_create(user=request.user, defaults={"steam_id": form.cleaned_data["steam_id"]})
        if profile.steam_id != form.cleaned_data["steam_id"]:
            profile.steam_id = form.cleaned_data["steam_id"]
            profile.save(update_fields=("steam_id", "updated_at"))
        messages.success(request, "SteamID salvo.")
    else:
        messages.error(request, "Informe um SteamID64 válido com 17 dígitos.")
    return redirect("dashboard")


@login_required
@require_POST
def add_ignored_game(request):
    form = IgnoredGameForm(request.POST)
    if form.is_valid():
        game = form.save(commit=False)
        game.user = request.user
        game.save()
        messages.success(request, f"{game.name} foi adicionado aos jogos ignorados.")
    else:
        messages.error(request, "Confira o AppID e o nome do jogo.")
    return redirect("dashboard")


@login_required
@require_POST
def remove_ignored_game(request, game_id):
    get_object_or_404(IgnoredGame, pk=game_id, user=request.user).delete()
    messages.success(request, "Jogo removido da lista de ignorados.")
    return redirect("dashboard")


@login_required
@require_POST
def generate_suggestions(request):
    profile = SteamProfile.objects.filter(user=request.user).first()
    if not profile:
        messages.error(request, "Cadastre seu SteamID antes de buscar sugestões.")
        return redirect("dashboard")
    try:
        suggestions = suggest_achievements(profile.steam_id, set(request.user.ignored_games.values_list("app_id", flat=True)))
    except SteamAPIError as exc:
        messages.error(request, str(exc))
        return redirect("dashboard")
    DailySuggestion.objects.update_or_create(user=request.user, date=timezone.localdate(), defaults={"achievements": suggestions})
    if suggestions:
        messages.success(request, "Sugestões de hoje atualizadas.")
    else:
        messages.info(request, "Não encontramos conquistas pendentes nos jogos consultados.")
    return redirect("dashboard")
