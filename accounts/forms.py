from django import forms

from .models import Profile


class UserAccountForm(forms.Form):
    display_name = forms.CharField(label='Nazwa wyświetlana', max_length=150)
    chip_number = forms.CharField(
        label='Numer chip', max_length=20,
        widget=forms.TextInput(attrs={'inputmode': 'numeric', 'autocomplete': 'off'}),
    )
    role = forms.ChoiceField(label='Rola', choices=Profile.ROLE_CHOICES)
    is_active_chip = forms.BooleanField(label='Chip aktywny', required=False, initial=True)
    chip_only_login = forms.BooleanField(
        label='Logowanie samym numerem chip (bez kodu autoryzacyjnego)', required=False,
        help_text='Każdy, kto zna numer chip tego konta, wejdzie na nie bez kodu — włączaj tylko dla kont '
                  'współdzielonych (np. komputer na hali). Niedostępne dla administratorów.',
    )

    def __init__(self, *args, profile=None, **kwargs):
        self.profile = profile
        super().__init__(*args, **kwargs)
        if profile is not None:
            self.fields['display_name'].initial = profile.display_name
            self.fields['chip_number'].initial = profile.chip_number
            self.fields['role'].initial = profile.role
            self.fields['is_active_chip'].initial = profile.is_active_chip
            self.fields['chip_only_login'].initial = profile.chip_only_login

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('chip_only_login') and cleaned.get('role') == Profile.ROLE_ADMIN:
            self.add_error('chip_only_login', 'Konto administratora nie może logować się samym numerem chip.')
        return cleaned

    def clean_chip_number(self):
        chip_number = self.cleaned_data['chip_number'].strip()
        qs = Profile.objects.filter(chip_number=chip_number)
        if self.profile is not None:
            qs = qs.exclude(pk=self.profile.pk)
        if qs.exists():
            raise forms.ValidationError('Ten numer chip jest już przypisany do innego konta.')
        return chip_number
