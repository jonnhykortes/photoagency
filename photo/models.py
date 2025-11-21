from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator

class Sesion(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sesiones")
    
    # Información del cliente sincronizada con User
    @property
    def nombre_cliente(self):
        return f"{self.usuario.first_name} {self.usuario.last_name}"
    
    @property
    def correo(self):
        return self.usuario.email
    
    # Teléfono editable por sesión
    telefono = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        validators=[RegexValidator(r'^\+?\d{7,15}$', 'Número de teléfono inválido')]
    )
    
    fecha = models.DateField()
    hora = models.TimeField()
    tipo_sesion = models.CharField(max_length=100)
    notas = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('usuario', 'fecha', 'hora')  # evita duplicados por usuario
        ordering = ['fecha', 'hora']  # ordena automáticamente por fecha y hora

    def __str__(self):
        return f"{self.nombre_cliente} - {self.tipo_sesion} ({self.fecha} {self.hora})"
