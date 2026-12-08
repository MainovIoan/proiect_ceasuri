from django import forms
from datetime import date
import re
import random
from django.core.exceptions import ValidationError
from .models import Ceas


def incepe_cu_majuscula(valoare):
    if not valoare[0].isupper():
        raise ValidationError("Textul trebuie sa inceapa cu litera mare.")


def fara_linkuri(valoare):
    if "http://" in valoare or "https://" in valoare or re.search(r"\w+\.\w+\.\w+", valoare):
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


TIPURI = ['neselectat', 'reclamatie', 'intrebare', 'review', 'cerere', 'programare']
DEPARTAMENTE = ['neselectat', 'comenzi', 'service', 'calitate', 'administratie', 'angajari']
DEPARTAMENTE_TIP = {
    'reclamatie': ['service', 'calitate', 'administratie'],
    'intrebare': ['comenzi', 'service'],
    'review': ['calitate', 'administratie'],
    'cerere': ['angajari', 'administratie', 'comenzi'],
    'programare': ['service'],
}
MINIM_ZILE = {'reclamatie': 2, 'intrebare': 2, 'review': 4, 'cerere': 4, 'programare': 2}


def doar_litere(valoare):
    if not re.fullmatch(r"[A-Za-z -]+", valoare):
        raise ValidationError("Textul poate contine doar litere, spatii si cratime.")


def majuscula_dupa_separator(valoare):
    if re.search(r"[ -][a-z]", valoare):
        raise ValidationError("Dupa spatiu sau cratima trebuie sa urmeze litera mare.")


def cuvinte(text):
    return re.findall(r"[A-Za-z0-9]+", text)


def varsta(data):
    azi = date.today()
    luni = (azi.year - data.year) * 12 + azi.month - data.month
    if azi.day < data.day:
        luni -= 1
    return luni // 12, luni % 12


def data_din_cnp(cnp):
    secol = 1900 if cnp[0] in "12" else 2000
    try:
        return date(secol + int(cnp[1:3]), int(cnp[3:5]), int(cnp[5:7]))
    except ValueError:
        return None


def genereaza_cod():
    cifre = [random.randint(0, 9) for i in range(5)]
    return "MC" + "".join(str(c) for c in cifre) + str(sum(cifre) % 10)


class ContactForm(forms.Form):
    nume = forms.CharField(
        max_length=10,
        validators=[incepe_cu_majuscula, doar_litere, majuscula_dupa_separator]
    )
    prenume = forms.CharField(
        max_length=30,
        required=False,
        help_text="Prenumele pot fi separate prin spatiu sau cratima",
        validators=[incepe_cu_majuscula, doar_litere, majuscula_dupa_separator]
    )
    cnp = forms.CharField(
        min_length=13,
        max_length=13,
        required=False,
        error_messages={"min_length": "CNP-ul trebuie sa aiba exact 13 cifre."}
    )
    data_nasterii = forms.DateField(widget=forms.DateInput(attrs={"type": "date"}))
    email = forms.EmailField()
    confirmare_email = forms.EmailField()
    telefon = forms.CharField(required=False, help_text="Format: 07xxxxxxxx")
    tip_mesaj = forms.ChoiceField(
        choices=[(t, t) for t in TIPURI],
        initial="neselectat",
        error_messages={"invalid_choice": "Tipul de mesaj ales nu exista."}
    )
    departament = forms.ChoiceField(
        choices=[(d, d) for d in DEPARTAMENTE],
        initial="neselectat",
        error_messages={"invalid_choice": "Departamentul ales nu exista."}
    )
    subiect = forms.CharField(
        max_length=100,
        validators=[incepe_cu_majuscula, doar_litere, fara_linkuri]
    )
    minim_zile = forms.IntegerField(
        min_value=1,
        label="Pentru review-uri si cereri minimul de zile de asteptare este 4, iar pentru celelalte tipuri este 2. Maximul e 30."
    )
    mesaj = forms.CharField(
        widget=forms.Textarea,
        label="Mesaj (semnati-va la final cu numele)",
        validators=[fara_linkuri]
    )
    gdpr = forms.BooleanField(required=False, label="Sunt de acord cu prelucrarea datelor")
    cod_cerere = forms.CharField(widget=forms.HiddenInput)

    def clean_data_nasterii(self):
        data = self.cleaned_data.get("data_nasterii")
        if varsta(data)[0] < 18:
            raise forms.ValidationError("Trebuie sa ai cel putin 18 ani.")
        return data

    def clean_mesaj(self):
        mesaj = self.cleaned_data.get("mesaj")
        lista = cuvinte(mesaj)
        if len(lista) < 5 or len(lista) > 100:
            raise forms.ValidationError("Mesajul trebuie sa aiba intre 5 si 100 de cuvinte.")
        for cuvant in lista:
            if len(cuvant) > 15:
                raise forms.ValidationError("Un cuvant nu poate avea mai mult de 15 caractere.")
        return mesaj

    def clean_tip_mesaj(self):
        tip = self.cleaned_data.get("tip_mesaj")
        if tip == "neselectat":
            raise forms.ValidationError("Alege un tip de mesaj.")
        return tip

    def clean_departament(self):
        departament = self.cleaned_data.get("departament")
        if departament == "neselectat":
            raise forms.ValidationError("Alege un departament.")
        return departament

    def clean_cnp(self):
        cnp = self.cleaned_data.get("cnp")
        if cnp:
            if not cnp.isdigit():
                raise forms.ValidationError("CNP-ul trebuie sa contina doar cifre.")
            if cnp[0] not in "1256":
                raise forms.ValidationError("CNP-ul trebuie sa inceapa cu 1, 2, 5 sau 6.")
            if not data_din_cnp(cnp):
                raise forms.ValidationError("Cifrele 2-7 din CNP nu formeaza o data valida.")
        return cnp

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email.split("@")[1] in ["guerillamail.com", "yopmail.com"]:
            raise forms.ValidationError("Nu se accepta adrese de email temporare.")
        return email

    def clean_gdpr(self):
        gdpr = self.cleaned_data.get("gdpr")
        if not gdpr:
            raise forms.ValidationError("Trebuie sa fii de acord cu prelucrarea datelor.")
        return gdpr

    def clean_cod_cerere(self):
        cod = self.cleaned_data.get("cod_cerere")
        if not re.fullmatch(r"MC\d{6}", cod) or sum(int(c) for c in cod[2:7]) % 10 != int(cod[7]):
            raise forms.ValidationError("Codul cererii nu este valid.")
        return cod

    def clean(self):
        cleaned_data = super().clean()
        nume = cleaned_data.get("nume")
        mesaj = cleaned_data.get("mesaj")
        tip = cleaned_data.get("tip_mesaj")
        departament = cleaned_data.get("departament")
        zile = cleaned_data.get("minim_zile")
        cnp = cleaned_data.get("cnp")
        data = cleaned_data.get("data_nasterii")
        if cleaned_data.get("email") != cleaned_data.get("confirmare_email"):
            raise forms.ValidationError("Adresele de email nu coincid.")
        if nume and mesaj and cuvinte(mesaj)[-1] != cuvinte(nume)[-1]:
            raise forms.ValidationError("Mesajul trebuie sa se termine cu numele tau (semnatura).")
        if tip and zile and (zile < MINIM_ZILE[tip] or zile > 30):
            raise forms.ValidationError(f"Pentru {tip} zilele de asteptare trebuie sa fie intre {MINIM_ZILE[tip]} si 30.")
        if cnp and data and data_din_cnp(cnp) != data:
            raise forms.ValidationError("CNP-ul nu corespunde cu data nasterii.")
        if tip and departament and departament not in DEPARTAMENTE_TIP[tip]:
            raise forms.ValidationError("Departamentul ales nu primeste acest tip de mesaj.")
        return cleaned_data
