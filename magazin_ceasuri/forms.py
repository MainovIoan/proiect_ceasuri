from django import forms
from django.core.exceptions import ValidationError
from .models import Ceas


def incepe_cu_majuscula(valoare):
    if not valoare[0].isupper():
        raise ValidationError("Textul trebuie sa inceapa cu litera mare.")


def fara_linkuri(valoare):
    if "http://" in valoare or "https://" in valoare:
        raise ValidationError("Textul nu poate contine linkuri.")


class CeasForm(forms.ModelForm):
    nume = forms.CharField(
        max_length=100,
        label="Numele ceasului",
        validators=[incepe_cu_majuscula, fara_linkuri]
    )
    descriere = forms.CharField(
        widget=forms.Textarea,
        validators=[fara_linkuri]
    )
    pret_euro = forms.DecimalField(
        decimal_places=2,
        help_text="Pretul de achizitie al ceasului, in euro",
        error_messages={"required": "Pretul in euro este obligatoriu."}
    )
    curs_euro = forms.DecimalField(
        decimal_places=4,
        help_text="Cursul euro-leu folosit pentru calculul pretului in lei",
        error_messages={"required": "Cursul euro este obligatoriu."}
    )

    class Meta:
        model = Ceas
        fields = ['nume', 'descriere', 'gen', 'diametru_carcasa', 'categorie', 'brand', 'materiale']
        labels = {
            'diametru_carcasa': "Diametrul carcasei (mm)",
            'materiale': "Materiale folosite",
        }

    def clean_diametru_carcasa(self):
        diametru = self.cleaned_data.get('diametru_carcasa')
        if diametru < 20 or diametru > 60:
            raise forms.ValidationError("Diametrul carcasei trebuie sa fie intre 20 si 60 mm.")
        return diametru

    def clean_pret_euro(self):
        pret_euro = self.cleaned_data.get('pret_euro')
        if pret_euro <= 0:
            raise forms.ValidationError("Pretul in euro trebuie sa fie pozitiv.")
        return pret_euro

    def clean_curs_euro(self):
        curs = self.cleaned_data.get('curs_euro')
        if curs < 4 or curs > 6:
            raise forms.ValidationError("Cursul euro trebuie sa fie intre 4 si 6 lei.")
        return curs

    def clean(self):
        cleaned_data = super().clean()
        gen = cleaned_data.get('gen')
        diametru = cleaned_data.get('diametru_carcasa')
        if gen == 'femei' and diametru and diametru > 42:
            raise forms.ValidationError("Ceasurile pentru femei nu pot avea diametrul carcasei mai mare de 42 mm.")
        return cleaned_data
