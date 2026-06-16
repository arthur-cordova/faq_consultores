from django import forms
from .models import Tutorial

class TutorialForm(forms.ModelForm):
    class Meta:
        model = Tutorial
        fields = ['titulo', 'descricao', 'video']  # 'video' é o campo do arquivo
        widgets = {
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Como usar o Power BI'}),
            'descricao': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Descreva o conteúdo do tutorial...'}),
            'video': forms.FileInput(attrs={'class': 'form-control'}),
        }