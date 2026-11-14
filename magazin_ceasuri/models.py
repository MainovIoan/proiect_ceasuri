from django.db import models
from django.contrib.postgres.fields import ArrayField

# Create your models here.


class Categorie(models.Model):
    class Meta:
        ordering = ['ordine_afisare']
        verbose_name = "categorie"
        verbose_name_plural = "categorii"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ordine_afisare__gte=1),
                name='categorie_ordine_pozitiva',
                violation_error_message="Ordinea de afisare trebuie sa fie cel putin 1!"
            )
        ]
    nume = models.CharField(
        max_length=50,
        unique=True,
        error_messages={
            'unique': "Exista deja o categorie cu acest nume.",
            'max_length': "Numele categoriei este prea lung (maxim 50 caractere)."
        }
    )
    descriere = models.TextField()
    culoare = models.CharField(
        max_length=7,
        default="#000000",
        help_text="Culoarea reprezentativa a categoriei, in format hex (de exemplu #1f2a38)"
    )
    sigla = models.CharField(
        max_length=100,
        help_text="Calea catre o imagine sau numele unui icon FontAwesome (de exemplu fa-clock)"
    )
    ordine_afisare = models.PositiveIntegerField(
        default=1,
        help_text="Pozitia categoriei in meniu: 1 este prima"
    )

    def __str__(self):
        return self.nume


class Brand(models.Model):
    class Meta:
        ordering = ['nume']
        verbose_name = "brand"
        verbose_name_plural = "branduri"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(an_infiintare__gte=1700) & models.Q(an_infiintare__lte=2100),
                name='brand_an_infiintare_valid',
                violation_error_message="Anul infiintarii trebuie sa fie intre 1700 si 2100!"
            )
        ]
    nume = models.CharField(
        max_length=50,
        unique=True,
        error_messages={
            'unique': "Exista deja un brand cu acest nume.",
            'max_length': "Numele brandului este prea lung (maxim 50 caractere)."
        }
    )
    tara_origine = models.CharField(max_length=50)
    an_infiintare = models.PositiveIntegerField()
    site_web = models.URLField(
        null=True,
        blank=True,
        error_messages={
            'invalid': "Introduceti o adresa web valida (de exemplu https://www.seiko.com)."
        }
    )

    def __str__(self):
        return self.nume


class Material(models.Model):
    class Meta:
        verbose_name = "material"
        verbose_name_plural = "materiale"
    nume = models.CharField(
        max_length=50,
        unique=True,
        error_messages={
            'unique': "Exista deja un material cu acest nume."
        }
    )
    hipoalergenic = models.BooleanField(default=False)
    descriere = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.nume


class ServiciuAditional(models.Model):
    class Meta:
        verbose_name = "serviciu aditional"
        verbose_name_plural = "servicii aditionale"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gte=0),
                name='serviciu_pret_pozitiv',
                violation_error_message="Pretul serviciului nu poate fi negativ!"
            ),
            models.CheckConstraint(
                condition=models.Q(durata_minute__gt=0),
                name='serviciu_durata_pozitiva',
                violation_error_message="Durata serviciului trebuie sa fie mai mare decat 0!"
            )
        ]
    nume = models.CharField(max_length=100, unique=True)
    pret = models.DecimalField(max_digits=8, decimal_places=2)
    durata_minute = models.PositiveIntegerField(
        help_text="Cat dureaza serviciul, in minute"
    )

    def __str__(self):
        return self.nume


class Ceas(models.Model):
    class Meta:
        ordering = ['nume']
        verbose_name = "ceas"
        verbose_name_plural = "ceasuri"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pret__gt=0),
                name='ceas_pret_pozitiv',
                violation_error_message="Pretul ceasului trebuie sa fie mai mare decat 0!"
            ),
            models.CheckConstraint(
                condition=models.Q(diametru_carcasa__gte=20) & models.Q(diametru_carcasa__lte=60),
                name='ceas_diametru_valid',
                violation_error_message="Diametrul carcasei trebuie sa fie intre 20 si 60 mm!"
            ),
            models.CheckConstraint(
                condition=models.Q(rezistenta_apa__lte=1000),
                name='ceas_rezistenta_apa_valida',
                violation_error_message="Rezistenta la apa nu poate depasi 1000 de metri!"
            )
        ]
        indexes = [
            models.Index(fields=['pret'], name='ceas_pret_idx'),
            models.Index(fields=['tip_mecanism'], name='ceas_tip_mecanism_idx'),
            models.Index(fields=['gen'], name='ceas_gen_idx'),
            models.Index(fields=['-data_adaugare'], name='ceas_data_adaugare_idx'),
        ]

    class TipMecanism(models.TextChoices):
        MECANIC = 'mecanic', 'mecanic'
        AUTOMATIC = 'automatic', 'automatic'
        QUARTZ = 'quartz', 'quartz'
        SMART = 'smart', 'smart'

    class Gen(models.TextChoices):
        BARBATI = 'barbati', 'barbati'
        FEMEI = 'femei', 'femei'
        UNISEX = 'unisex', 'unisex'

    nume = models.CharField(
        max_length=100,
        unique=True,
        error_messages={
            'unique': "Exista deja un ceas cu acest nume.",
            'blank': "Numele ceasului nu poate fi gol.",
            'max_length': "Numele ceasului este prea lung (maxim 100 caractere)."
        }
    )
    descriere = models.TextField(null=True)
    pret = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        error_messages={
            "max_digits": "Numarul total de cifre nu poate depasi 8.",
            "max_decimal_places": "Nu pot fi mai mult de 2 zecimale.",
            "invalid": "Introduceti un numar valid (de exemplu: 1299.99)."
        }
    )
    stoc = models.PositiveIntegerField(
        default=0,
        help_text="Numarul de bucati disponibile in magazin"
    )
    tip_mecanism = models.CharField(
        max_length=20,
        choices=TipMecanism.choices,
        default=TipMecanism.QUARTZ
    )
    gen = models.CharField(
        max_length=20,
        choices=Gen.choices,
        default=Gen.UNISEX
    )
    diametru_carcasa = models.FloatField(
        help_text="Diametrul carcasei in milimetri, intre 20 si 60"
    )
    rezistenta_apa = models.PositiveIntegerField(
        null=True,
        help_text="Rezistenta la apa in metri (de exemplu 50, 100, 200)"
    )
    are_cronograf = models.BooleanField(default=False)
    data_lansare = models.DateField(null=True)
    culori_disponibile = ArrayField(
        models.CharField(max_length=30, blank=True),
        default=list,
        blank=True,
        help_text="Culorile in care se gaseste ceasul, separate prin virgula"
    )
    imagine = models.ImageField(upload_to='ceasuri/', null=True, blank=True)
    data_adaugare = models.DateTimeField(auto_now_add=True)
    categorie = models.ForeignKey(Categorie, on_delete=models.PROTECT, related_name="ceasuri")
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="ceasuri")
    materiale = models.ManyToManyField(Material, related_name="ceasuri")
    servicii = models.ManyToManyField(ServiciuAditional, related_name="ceasuri", blank=True)

    def __str__(self):
        return f"{self.nume} ({self.brand})"


class SediuCompanie(models.Model):
    class Meta:
        ordering = ['oras']
        verbose_name = "sediu companie"
        verbose_name_plural = "sedii companie"
    oras = models.CharField(max_length=50)
    adresa = models.CharField(max_length=200)
    telefon = models.CharField(max_length=20)
    data_deschidere = models.DateField(null=True)

    def __str__(self):
        return f"{self.oras}, {self.adresa}"


class Vitrina(models.Model):
    class Meta:
        verbose_name = "vitrina"
        verbose_name_plural = "vitrine"
        constraints = [
            models.UniqueConstraint(fields=['sediu', 'nr_vitrina'], name='vitrina_unica_in_sediu'),
            models.CheckConstraint(
                condition=models.Q(etaj__gte=-2) & models.Q(etaj__lte=10),
                name='vitrina_etaj_valid',
                violation_error_message="Etajul trebuie sa fie intre -2 si 10!"
            )
        ]
    sediu = models.ForeignKey(SediuCompanie, on_delete=models.CASCADE, related_name="vitrine")
    nr_vitrina = models.PositiveIntegerField()
    etaj = models.IntegerField(default=0)
    iluminata = models.BooleanField(default=True)
    ceasuri = models.ManyToManyField(Ceas, related_name="vitrine", blank=True)

    def __str__(self):
        return f"Vitrina {self.nr_vitrina} - {self.sediu.oras}"
