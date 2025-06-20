from django import forms
from .models import Menu, Categorie, Avis

class MenuForm(forms.ModelForm):
    class Meta:
        model = Menu
        fields = ['nom', 'description', 'prix', 'image', 'disponibilite', 'numCat']

        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'prix': forms.NumberInput(attrs={'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'disponibilite': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'numCat': forms.Select(attrs={'class': 'form-control'})
        }



class CategorieForm(forms.ModelForm):
    class Meta:
        model = Categorie
        fields = ['nom']

        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'})
        }




class AvisForm(forms.ModelForm):
    class Meta:
        model = Avis
        fields = ['note', 'commentaire']
        widgets = {
            'note': forms.RadioSelect(choices=[(i, f"{i} ★") for i in range(1, 6)]),
            'commentaire': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Laissez un commentaire...'}),
        }

