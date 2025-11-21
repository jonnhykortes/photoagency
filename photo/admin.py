from django.contrib import admin
from .models import Sesion

@admin.register(Sesion)
class SesionAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "tipo_sesion", "fecha", "hora", "notas")
    list_filter = ("tipo_sesion", "fecha")
    search_fields = ("usuario__username", "notas")
