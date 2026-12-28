from unittest.mock import patch

from django.test import SimpleTestCase

from .steam import SteamAPIError, get_achievement_details, suggest_achievements


class AchievementSuggestionTests(SimpleTestCase):
    @patch("tracker.steam._get")
    def test_suggestion_uses_schema_details(self, get):
        def steam_response(path, **params):
            if "GetOwnedGames" in path:
                return {"response": {"games": [{"appid": 42, "name": "Jogo", "playtime_forever": 5}]}}
            if "GetPlayerAchievements" in path:
                return {"playerstats": {"success": True, "achievements": [
                    {"apiname": "FIRST", "achieved": 0},
                    {"apiname": "DONE", "achieved": 1},
                ]}}
            return {"game": {"availableGameStats": {"achievements": [
                {"name": "FIRST", "displayName": "Primeira", "description": "Complete a fase", "icon": "https://example.com/icon.jpg"},
            ]}}}

        get.side_effect = steam_response
        self.assertEqual(suggest_achievements("123", set()), [{
            "appid": 42,
            "game": "Jogo",
            "name": "Primeira",
            "description": "Complete a fase",
            "icon": "https://example.com/icon.jpg",
        }])

    @patch("tracker.steam._get", side_effect=SteamAPIError("Indisponível"))
    def test_schema_failure_returns_empty_details(self, get):
        self.assertEqual(get_achievement_details(42), {})

    @patch("tracker.steam._get")
    def test_suggestion_falls_back_when_schema_is_unavailable(self, get):
        get.side_effect = [
            {"response": {"games": [{"appid": 42, "name": "Jogo", "playtime_forever": 5}]}},
            {"playerstats": {"success": True, "achievements": [{"apiname": "FIRST", "achieved": 0}]}},
            SteamAPIError("Indisponível"),
        ]
        suggestion = suggest_achievements("123", set())[0]
        self.assertEqual(suggestion["name"], "FIRST")
        self.assertEqual(suggestion["icon"], "")
        self.assertEqual(suggestion["description"], "Sem descrição disponível.")
