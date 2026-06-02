from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import CustomUser, DoctorProfile


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        error_messages={
            'required': "Veuillez saisir votre adresse email.",
            'invalid': "Veuillez saisir une adresse email valide.",
            'unique': "Cette adresse email est déjà utilisée.",
        },
    )
    first_name = forms.CharField(max_length=50, required=True, label="Prénom",
        error_messages={'required': "Veuillez saisir votre prénom."})
    last_name = forms.CharField(max_length=50, required=True, label="Nom",
        error_messages={'required': "Veuillez saisir votre nom."})
    phone = forms.CharField(max_length=20, required=False, label="Téléphone")
    role = forms.ChoiceField(choices=CustomUser.ROLE_CHOICES, label="Je suis",
        error_messages={'required': "Veuillez sélectionner votre rôle.", 'invalid_choice': "Rôle invalide."})

    class Meta:
        model = CustomUser
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'role', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'field'})

    def clean_email(self):
        email = self.cleaned_data.get('email', '').lower()
        if CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("Cette adresse email est déjà utilisée.")
        return email


class LoginForm(AuthenticationForm):
    username = forms.EmailField(
        label="Adresse email",
        widget=forms.EmailInput(attrs={'autocomplete': 'email'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'field'})


class DoctorProfileForm(forms.ModelForm):
    class Meta:
        model = DoctorProfile
        fields = ['specialty', 'bio', 'consultation_duration', 'address']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'field'})


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ['first_name', 'last_name', 'email', 'phone']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'field'})
