from django import forms
from .models import Liability


class LiabilityForm(forms.ModelForm):
    long_term = forms.BooleanField(required=False)  # Add the long_term field

    class Meta:
        model = Liability
        fields = ['name', 'amount', 'interest_rate', 'date', 'end_date', 'long_term']  # Include the long_term field

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'interest_rate': forms.NumberInput(attrs={'class': 'form-control'}),
            'end_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'long_term': forms.CheckboxInput(attrs={'class': 'form-check-input'}),  # Style the checkbox if needed
        }

    def clean(self):
        cleaned_data = super().clean()
        long_term = cleaned_data.get('long_term')
        start_date = cleaned_data.get('date')
        end_date = cleaned_data.get('end_date')
        interest_rate = cleaned_data.get('interest_rate')

        if long_term:
            cleaned_data['long_term'] = True

            if not end_date:
                self.add_error('end_date', 'End date is required for long-term liabilities.')
            elif start_date and end_date <= start_date:
                self.add_error('end_date', 'End date must be after the start date.')

            if interest_rate in (None, ''):
                cleaned_data['interest_rate'] = 0
        else:
            cleaned_data['end_date'] = None
            cleaned_data['interest_rate'] = None

        return cleaned_data