from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    # Admin de Django
    path('admin/', admin.site.urls),

    # Rutas de la app 'photo'
    path('', include('photo.urls')),  # La raíz apunta al index público
]
