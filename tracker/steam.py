import random

import requests
from django.conf import settings

API_ROOT = "https://api.steampowered.com"


class SteamAPIError(Exception):
    pass


def get_persona_name(steam_id):
    try:
        data = _get("ISteamUser/GetPlayerSummaries/v2/", steamids=steam_id)
    except SteamAPIError:
        return ""
    players = data.get("response", {}).get("players", [])
    return players[0].get("personaname", "") if players else ""


def _get(path, **params):
    key = getattr(settings, "STEAM_API_KEY", "")
    if not key:
        raise SteamAPIError("Configure STEAM_API_KEY no arquivo .env para conectar à Steam.")
    params["key"] = key
    try:
        response = requests.get(f"{API_ROOT}/{path}", params=params, timeout=15)
        response.raise_for_status()
        return response.json()
    except (requests.RequestException, ValueError) as exc:
        raise SteamAPIError("Não foi possível consultar a Steam agora. Tente novamente mais tarde.") from exc


def get_achievement_details(app_id):
    try:
        data = _get("ISteamUserStats/GetSchemaForGame/v2/", appid=app_id, l="portuguese")
    except SteamAPIError:
        return {}
    achievements = data.get("game", {}).get("availableGameStats", {}).get("achievements", [])
    return {item["name"]: item for item in achievements if item.get("name")}


def suggest_achievements(steam_id, ignored_app_ids):
    data = _get("IPlayerService/GetOwnedGames/v1/", steamid=steam_id, include_appinfo=1, include_played_free_games=1)
    games = data.get("response", {}).get("games", [])
    games = [game for game in games if game.get("appid") not in ignored_app_ids and game.get("playtime_forever", 0) > 0]
    random.shuffle(games)

    suggestions = []
    for game in games[:20]:
        try:
            result = _get("ISteamUserStats/GetPlayerAchievements/v1/", steamid=steam_id, appid=game["appid"])
        except SteamAPIError:
            # Jogos sem conquistas ou com dados indisponíveis não impedem as outras consultas.
            continue
        player = result.get("playerstats", {})
        if not player.get("success"):
            continue
        pending = [a for a in player.get("achievements", []) if not a.get("achieved")]
        if pending:
            achievement = random.choice(pending)
            details = get_achievement_details(game["appid"]).get(achievement.get("apiname"), {})
            suggestions.append({
                "appid": game["appid"],
                "game": game.get("name", f"Jogo {game['appid']}"),
                "name": details.get("displayName") or achievement.get("name") or achievement.get("apiname") or "Conquista",
                "description": details.get("description") or achievement.get("description") or "Sem descrição disponível.",
                "icon": details.get("icon") or achievement.get("icon") or "",
            })
        if len(suggestions) >= 3:
            break
    return suggestions
