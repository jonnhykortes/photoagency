from django.urls import path
from . import views

urlpatterns = [
    # -----------------------------
    # PÁGINAS PÚBLICAS
    # -----------------------------
    path("", views.index, name="index"),
    path("contacto/", views.contacto, name="contacto"),
    path("equipo/", views.equipo, name="equipo"),
    path("portafolio/", views.portafolio, name="portafolio"),
    path("servicios/", views.servicios, name="servicios"),

    # -----------------------------
    # LOGIN / LOGOUT / REGISTRO
    # -----------------------------
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("registro/", views.registro, name="registro"),

    # -----------------------------
    # DASHBOARD / PANEL
    # -----------------------------
    path("admin/dashboard/", views.admin_dashboard, name="admin_dashboard"),
    path("panel-admin/", views.panel_admin, name="panel_admin"),
    path("panel-cliente/", views.panel_cliente, name="panel_cliente"),

    # -----------------------------
    # CRUD SESIONES
    # -----------------------------
    path("sesiones/crear/", views.crear_sesion, name="crear_sesion"),
    path("sesiones/editar/<int:id>/", views.editar_sesion, name="editar_sesion"),
    path("sesiones/eliminar/<int:id>/", views.eliminar_sesion, name="eliminar_sesion"),
]
