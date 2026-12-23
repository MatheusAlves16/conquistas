from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("cadastro/", views.signup, name="signup"),
    path("steam/entrar/", views.steam_login, name="steam_login"),
    path("steam/retorno/", views.steam_callback, name="steam_callback"),
    path("painel/", views.dashboard, name="dashboard"),
    path("steam/", views.save_steam_profile, name="save_steam_profile"),
    path("jogos-ignorados/", views.add_ignored_game, name="add_ignored_game"),
    path("jogos-ignorados/<int:game_id>/remover/", views.remove_ignored_game, name="remove_ignored_game"),
    path("sugestoes/", views.generate_suggestions, name="generate_suggestions"),
]
