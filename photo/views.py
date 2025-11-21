from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import IntegrityError, transaction
from datetime import date

from .models import Sesion
from .forms import SesionForm

# -----------------------------
# LOGIN
# -----------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("panel_admin" if user.is_superuser else "panel_cliente")
        messages.error(request, "Credenciales incorrectas")
    return render(request, "login.html")


# -----------------------------
# LOGOUT
# -----------------------------
@login_required
def logout_view(request):
    logout(request)
    return redirect("login")


# -----------------------------
# REGISTRO
# -----------------------------
def registro(request):
    if request.method == "POST":
        first_name = request.POST.get("first_name", "").strip()
        last_name = request.POST.get("last_name", "").strip()
        email = request.POST.get("email", "").strip()
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        password2 = request.POST.get("password2", "")

        # Validaciones
        if password != password2:
            messages.error(request, "Las contraseñas no coinciden.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "El usuario ya existe.")
        elif User.objects.filter(email=email).exists():
            messages.error(request, "El correo electrónico ya está registrado.")
        else:
            try:
                User.objects.create_user(
                    username=username,
                    password=password,
                    first_name=first_name,
                    last_name=last_name,
                    email=email
                )
                messages.success(request, "Cuenta creada correctamente. Ahora inicia sesión.")
                return redirect("login")
            except Exception:
                messages.error(request, "Ocurrió un error al crear la cuenta. Intenta nuevamente.")

    return render(request, "registro.html")


# -----------------------------
# PÁGINAS ESTÁTICAS
# -----------------------------
def index(request):
    return render(request, "photo/index.html")

def contacto(request):
    return render(request, "photo/contacto.html")

def equipo(request):
    return render(request, "photo/equipo.html")

def portafolio(request):
    return render(request, "photo/portafolio.html")

def servicios(request):
    return render(request, "photo/servicios.html")


# -----------------------------
# PANEL ADMIN DASHBOARD
# -----------------------------
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect("panel_cliente")

    total_sesiones = Sesion.objects.count()
    total_clientes = User.objects.count()
    proximas_sesiones = Sesion.objects.filter(fecha__gte=date.today()).count()
    sesiones_recientes = Sesion.objects.order_by("-fecha", "-hora")[:5]

    context = {
        "total_sesiones": total_sesiones,
        "total_clientes": total_clientes,
        "proximas_sesiones": proximas_sesiones,
        "sesiones_recientes": sesiones_recientes,
    }
    return render(request, "dashboard_admin.html", context)


# -----------------------------
# PANEL ADMIN (LISTA COMPLETA)
# -----------------------------
@login_required
def panel_admin(request):
    if not request.user.is_superuser:
        return redirect("panel_cliente")

    sesiones = Sesion.objects.select_related("usuario").all()
    return render(request, "panel_admin.html", {"sesiones": sesiones})


# -----------------------------
# PANEL CLIENTE (SOLO SUS SESIONES)
# -----------------------------
@login_required
def panel_cliente(request):
    sesiones = Sesion.objects.filter(usuario=request.user)
    return render(request, "panel_cliente.html", {"sesiones": sesiones})


# -----------------------------
# CREAR SESIÓN
# -----------------------------
@login_required
def crear_sesion(request):
    if request.method == "POST":
        form = SesionForm(request.POST)
        if form.is_valid():
            sesion = form.save(commit=False)
            sesion.usuario = request.user
            try:
                with transaction.atomic():
                    sesion.save()
                    messages.success(request, "Sesión creada correctamente.")
                    return redirect("panel_admin" if request.user.is_superuser else "panel_cliente")
            except IntegrityError:
                messages.error(request, "Ocurrió un error al guardar la sesión.")
    else:
        form = SesionForm()
    return render(request, "sesiones/crear.html", {"form": form})


# -----------------------------
# EDITAR SESIÓN
# -----------------------------
@login_required
def editar_sesion(request, id):
    sesion = get_object_or_404(Sesion, id=id)
    if not request.user.is_superuser and sesion.usuario != request.user:
        return redirect("panel_cliente")

    if request.method == "POST":
        form = SesionForm(request.POST, instance=sesion)
        if form.is_valid():
            try:
                with transaction.atomic():
                    form.save()
                    messages.success(request, "Sesión editada correctamente.")
                    return redirect("panel_admin" if request.user.is_superuser else "panel_cliente")
            except IntegrityError:
                messages.error(request, "Ocurrió un error al editar la sesión.")
    else:
        form = SesionForm(instance=sesion)

    return render(request, "sesiones/editar.html", {"form": form, "sesion": sesion})


# -----------------------------
# ELIMINAR SESIÓN
# -----------------------------
@login_required
def eliminar_sesion(request, id):
    sesion = get_object_or_404(Sesion, id=id)
    if not request.user.is_superuser and sesion.usuario != request.user:
        return redirect("panel_cliente")

    if request.method == "POST":
        sesion.delete()
        messages.success(request, "Sesión eliminada correctamente.")
        return redirect("panel_admin" if request.user.is_superuser else "panel_cliente")

    return render(request, "sesiones/eliminar_confirm.html", {"sesion": sesion})
