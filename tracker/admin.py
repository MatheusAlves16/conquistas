from django.contrib import admin

from .models import DailySuggestion, IgnoredGame, SteamProfile

admin.site.register(SteamProfile)
admin.site.register(IgnoredGame)
admin.site.register(DailySuggestion)
