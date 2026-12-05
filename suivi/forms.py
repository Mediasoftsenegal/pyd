from django import forms


class ImportForm(forms.Form):
    fichier = forms.FileField(label="Tableau de bord (.xlsx)")

    def clean_fichier(self):
        f = self.cleaned_data["fichier"]
        if not f.name.lower().endswith(".xlsx"):
            raise forms.ValidationError("Le fichier doit être au format .xlsx.")
        return f
