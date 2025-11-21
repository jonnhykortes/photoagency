from django import forms
from .models import Sesion
from django.core.exceptions import ValidationError
from datetime import date, time

class SesionForm(forms.ModelForm):
    class Meta:
        model = Sesion
        fields = ['telefono', 'fecha', 'hora', 'tipo_sesion', 'notas']
        widgets = {
            'fecha': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'hora': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'tipo_sesion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Escribe el tipo de sesión'}),
            'notas': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    # ------------------------
    # Validación de teléfono
    # ------------------------
    def clean_telefono(self):
        telefono = self.cleaned_data['telefono'].strip()
        if not telefono.isdigit():
            raise ValidationError("El teléfono solo puede contener números.")
        if len(telefono) < 7 or len(telefono) > 15:
            raise ValidationError("El teléfono debe tener entre 7 y 15 dígitos.")
        return telefono

    # ------------------------
    # Validación de fecha
    # ------------------------
    def clean_fecha(self):
        fecha = self.cleaned_data['fecha']
        hoy = date.today()
        if fecha < hoy:
            raise ValidationError("La fecha no puede ser anterior a hoy.")
        if fecha.year > 2100:
            raise ValidationError("La fecha es demasiado lejana.")
        return fecha

    # ------------------------
    # Validación de hora
    # ------------------------
    def clean_hora(self):
        hora = self.cleaned_data['hora']
        hora_min = time(8, 0)
        hora_max = time(20, 0)
        if hora < hora_min or hora > hora_max:
            raise ValidationError("La hora debe estar entre 08:00 y 20:00.")
        return hora

    # ------------------------
    # Validación combinada fecha + hora (duplicados)
    # ------------------------
    def clean(self):
        cleaned_data = super().clean()
        fecha = cleaned_data.get('fecha')
        hora = cleaned_data.get('hora')

        if fecha and hora:
            qs = Sesion.objects.filter(fecha=fecha, hora=hora)
            if self.instance.pk:
                # Al editar, excluye la sesión actual
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                self.add_error('hora', "Ya hay una sesión agendada en esta fecha y hora.")
        return cleaned_data

    # ------------------------
    # Validación de tipo de sesión
    # ------------------------
    def clean_tipo_sesion(self):
        tipo = self.cleaned_data['tipo_sesion'].strip()
        if not tipo:
            raise ValidationError("Debes especificar el tipo de sesión.")
        if len(tipo) > 100:
            raise ValidationError("El tipo de sesión es demasiado largo (máximo 100 caracteres).")
        return tipo

    # ------------------------
    # Validación de notas
    # ------------------------
    def clean_notas(self):
        notas = self.cleaned_data.get('notas', '').strip()
        if len(notas) > 500:
            raise ValidationError("Las notas son demasiado largas (máximo 500 caracteres).")
        return notas
