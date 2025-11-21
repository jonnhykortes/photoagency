from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from datetime import date
from photo.models import Sesion
from photo.forms import SesionForm

# -----------------------------
# LOGIN
# -----------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('admin_dashboard' if user.is_superuser else 'cliente_dashboard')
        else:
            messages.error(request, "Usuario o contraseña incorrectos.")

    return render(request, 'login.html')


# -----------------------------
# LOGOUT
# -----------------------------
def logout_view(request):
    logout(request)
    return redirect('login')


# -----------------------------
# REGISTRO
# -----------------------------
def registro_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        password2 = request.POST.get("password2")

        if password != password2:
            messages.error(request, "Las contraseñas no coinciden.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "El usuario ya existe.")
        else:
            User.objects.create_user(username=username, password=password)
            messages.success(request, "Cuenta creada correctamente. Ya puedes iniciar sesión.")
            return redirect('login')

    return render(request, 'registro.html')


# -----------------------------
# DASHBOARDS
# -----------------------------
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('cliente_dashboard')

    total_sesiones = Sesion.objects.count()
    total_clientes = User.objects.count()
    proximas_sesiones = Sesion.objects.filter(fecha__gte=date.today()).count()
    sesiones_recientes = Sesion.objects.order_by('-fecha', '-hora')[:5]

    context = {
        "total_sesiones": total_sesiones,
        "total_clientes": total_clientes,
        "proximas_sesiones": proximas_sesiones,
        "sesiones_recientes": sesiones_recientes,
    }
    return render(request, 'dashboard_admin.html', context)


@login_required
def cliente_dashboard(request):
    if request.user.is_superuser:
        return redirect('admin_dashboard')
    sesiones = Sesion.objects.filter(cliente=request.user)
    return render(request, 'dashboard_cliente.html', {"sesiones": sesiones})


# -----------------------------
# VISTAS PÚBLICAS
# -----------------------------
def index(request):
    return render(request, 'ejemplo/index.html')

def contacto(request):
    return render(request, 'ejemplo/contacto.html')

def equipo(request):
    return render(request, 'ejemplo/equipo.html')

def portafolio(request):
    return render(request, 'ejemplo/portafolio.html')

def servicios(request):
    return render(request, 'ejemplo/servicios.html')


# -----------------------------
# CRUD SESIONES (App: photo)
# -----------------------------
@login_required
def panel_admin(request):
    if not request.user.is_superuser:
        return redirect('cliente_dashboard')

    sesiones = Sesion.objects.select_related('cliente').all()
    return render(request, 'panel_admin.html', {"sesiones": sesiones})


@login_required
def panel_cliente(request):
    sesiones = Sesion.objects.filter(cliente=request.user)
    return render(request, 'panel_cliente.html', {"sesiones": sesiones})


@login_required
def crear_sesion(request):
    if request.method == "POST":
        form = SesionForm(request.POST)
        if form.is_valid():
            sesion = form.save(commit=False)
            if not request.user.is_superuser:
                sesion.cliente = request.user
            sesion.save()
            return redirect('panel_admin' if request.user.is_superuser else 'panel_cliente')
    else:
        form = SesionForm()

    return render(request, 'sesiones/crear.html', {"form": form})


@login_required
def editar_sesion(request, id):
    sesion = get_object_or_404(Sesion, id=id)
    if not request.user.is_superuser and sesion.cliente != request.user:
        return redirect('panel_cliente')

    if request.method == "POST":
        form = SesionForm(request.POST, instance=sesion)
        if form.is_valid():
            form.save()
            return redirect('panel_admin' if request.user.is_superuser else 'panel_cliente')
    else:
        form = SesionForm(instance=sesion)

    return render(request, 'sesiones/editar.html', {"form": form, "sesion": sesion})


@login_required
def eliminar_sesion(request, id):
    sesion = get_object_or_404(Sesion, id=id)
    if not request.user.is_superuser and sesion.cliente != request.user:
        return redirect('panel_cliente')

    if request.method == "POST":
        sesion.delete()
        return redirect('panel_admin' if request.user.is_superuser else 'panel_cliente')

    return render(request, 'sesiones/eliminar_confirm.html', {"sesion": sesion})
