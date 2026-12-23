from django.conf import settings
from django.db import models


class SteamProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="steam_profile")
    steam_id = models.CharField(max_length=32, unique=True, verbose_name="SteamID64")
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Steam {self.steam_id} ({self.user})"


class IgnoredGame(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ignored_games")
    app_id = models.PositiveBigIntegerField()
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("user", "app_id"), name="unique_ignored_game_per_user")]
        ordering = ("name",)

    def __str__(self):
        return self.name


class DailySuggestion(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="daily_suggestions")
    date = models.DateField()
    achievements = models.JSONField(default=list)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=("user", "date"), name="unique_daily_suggestion_per_user")]
        ordering = ("-date",)
