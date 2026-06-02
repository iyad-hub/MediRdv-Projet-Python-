from django import forms
from .models import DoctorAvailability, Appointment


class AvailabilityForm(forms.ModelForm):
    class Meta:
        model = DoctorAvailability
        fields = ['day_of_week', 'start_time', 'end_time', 'is_active']
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != 'is_active':
                field.widget.attrs.update({'class': 'field'})

    def clean(self):
        cleaned_data = super().clean()
        start = cleaned_data.get('start_time')
        end = cleaned_data.get('end_time')
        if start and end and start >= end:
            raise forms.ValidationError("L'heure de fin doit être après l'heure de début.")
        return cleaned_data


class AppointmentBookingForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['date', 'start_time', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'field'}),
            'start_time': forms.Select(attrs={'class': 'field'}),
            'reason': forms.Textarea(attrs={'rows': 3, 'class': 'field'}),
        }

    def __init__(self, *args, **kwargs):
        self.doctor = kwargs.pop('doctor', None)
        super().__init__(*args, **kwargs)
        self.fields['start_time'] = forms.ChoiceField(
            choices=[], widget=forms.Select(attrs={'class': 'field'}),
            label="Créneau horaire"
        )

    def set_available_slots(self, slots):
        self.fields['start_time'].choices = [('', '-- Choisir un créneau --')] + [
            (s.strftime('%H:%M'), s.strftime('%H:%M')) for s in slots
        ]


class CancelAppointmentForm(forms.Form):
    reason = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'field'}),
        required=False,
        label="Motif d'annulation (optionnel)"
    )


class DoctorNotesForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['notes', 'status']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3, 'class': 'field'}),
            'status': forms.Select(attrs={'class': 'field'}),
        }
