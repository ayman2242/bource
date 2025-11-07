from django import forms
from .models import MyData, StudentInfo, DesiredSpecialty, ApplicationDocuments

class MyDataForm(forms.ModelForm):
    class Meta:
        model = MyData
        exclude = ['status']  # exclude the status field so it's not shown in the form

    widgets = {
        'first_name': forms.TextInput(attrs={'class': 'form-control'}),
        'second_name': forms.TextInput(attrs={'class': 'form-control'}),
        'number_phone': forms.TextInput(attrs={'class': 'form-control'}),
        'adresse': forms.TextInput(attrs={'class': 'form-control'}),
        'cart_nationale': forms.TextInput(attrs={'class': 'form-control'}),
        'email': forms.EmailInput(attrs={'class': 'form-control'}),
    }
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.status:
            self.instance.status = 'pending'
    
class StudentInfoForm(forms.ModelForm):
    class Meta:
        model = StudentInfo
        exclude = ['student']  # we'll set it in the view
    widgets = {
        'chaaeba': forms.Select(attrs={'class': 'form-control'}),
        'maslak': forms.Select(attrs={'class': 'form-control'}),
        'sana': forms.Select(attrs={'class': 'form-control'}),
        'dowra': forms.Select(attrs={'class': 'form-control'}),
        'national_exam_score': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        'regional_exam_score': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
        'institution': forms.TextInput(attrs={'class': 'form-control'}),
        'region': forms.TextInput(attrs={'class': 'form-control'}),
    }


class DesiredSpecialtyForm(forms.ModelForm):
    class Meta:
        model = DesiredSpecialty
        exclude = ['student']
    widgets = {
        'specialty': forms.RadioSelect(attrs={'class': 'form-control'}),
    }


class ApplicationDocumentsForm(forms.ModelForm):
    class Meta:
        model = ApplicationDocuments
        exclude = ['student']
    widgets = {
        'request_letter': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        'baccalaureate_copy': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        'bac_grades_copy': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        'acceptance_certificate': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        'national_card_copy': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        'guardian_card_copy': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
    }
    