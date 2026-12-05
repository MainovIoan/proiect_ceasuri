import csv
from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html
from .models import Categorie, Brand, Material, ServiciuAditional, Ceas, SediuCompanie, Vitrina

# Register your models here.
admin.site.site_title = "Ceasornicaria Mainov"
admin.site.site_header = "Administrare Ceasornicaria Mainov"
admin.site.index_title = "Panou de administrare"
admin.site.site_url = "/magazin_ceasuri/"


class CategorieAdmin(admin.ModelAdmin):
    search_fields = ['nume', 'descriere']
    search_help_text = "Cauta dupa numele sau descrierea categoriei"


class BrandAdmin(admin.ModelAdmin):
    fields = ['nume', 'site_web', 'tara_origine', 'an_infiintare']
    search_fields = ['nume', 'tara_origine']
    search_help_text = "Cauta dupa numele brandului sau dupa tara de origine"


class MaterialAdmin(admin.ModelAdmin):
    search_fields = ['nume', 'descriere']
    search_help_text = "Cauta dupa numele sau descrierea materialului"


class ServiciuAditionalAdmin(admin.ModelAdmin):
    search_fields = ['nume', 'pret']
    search_help_text = "Cauta dupa numele sau pretul serviciului"


class CeasAdmin(admin.ModelAdmin):
    list_display = ['nume', 'pret_colorat', 'stoc', 'brand', 'brand__tara_origine', 'categorie']
    search_fields = ['nume', 'descriere']
    search_help_text = "Cauta dupa numele sau descrierea ceasului"
    ordering = ['-pret']
    list_filter = ['tip_mecanism', 'gen', 'brand']
    list_per_page = 5
    fieldsets = [
        ("Date principale", {
            "fields": ['nume', 'descriere', 'pret', 'stoc', 'tip_mecanism', 'gen', 'diametru_carcasa',
                       'rezistenta_apa', 'are_cronograf', 'data_lansare', 'categorie', 'brand', 'materiale']
        }),
        ("Date optionale", {
            "classes": ["collapse"],
            "fields": ['culori_disponibile', 'imagine', 'servicii']
        }),
    ]
    actions = ['stoc_zero', 'export_csv']

    @admin.display(description="Pret", ordering="pret")
    def pret_colorat(self, obj):
        return format_html('<b style="color: #b8860b;">{} lei</b>', obj.pret)

    @admin.action(description="Seteaza stocul la 0")
    def stoc_zero(self, request, queryset):
        queryset.update(stoc=0)

    @admin.action(description="Exporta in CSV")
    def export_csv(self, request, queryset):
        raspuns = HttpResponse(content_type="text/csv")
        raspuns["Content-Disposition"] = 'attachment; filename="ceasuri.csv"'
        scriere = csv.writer(raspuns)
        scriere.writerow(["nume", "pret", "stoc"])
        for ceas in queryset:
            scriere.writerow([ceas.nume, ceas.pret, ceas.stoc])
        return raspuns


class SediuCompanieAdmin(admin.ModelAdmin):
    search_fields = ['oras', 'adresa']
    search_help_text = "Cauta dupa oras sau adresa"


class VitrinaAdmin(admin.ModelAdmin):
    search_fields = ['sediu__oras', 'nr_vitrina']
    search_help_text = "Cauta dupa orasul sediului sau numarul vitrinei"


admin.site.register(Categorie, CategorieAdmin)
admin.site.register(Brand, BrandAdmin)
admin.site.register(Material, MaterialAdmin)
admin.site.register(ServiciuAditional, ServiciuAditionalAdmin)
admin.site.register(Ceas, CeasAdmin)
admin.site.register(SediuCompanie, SediuCompanieAdmin)
admin.site.register(Vitrina, VitrinaAdmin)
