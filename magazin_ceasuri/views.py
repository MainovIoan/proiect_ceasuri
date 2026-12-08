from django.shortcuts import render, redirect
from django.http import HttpResponse, HttpResponseForbidden
from django.conf import settings
from django.contrib import messages
from datetime import datetime
import logging
from .forms import CeasForm, ContactForm, varsta, genereaza_cod, MINIM_ZILE, DEPARTAMENTE
import os
import re
import json
import time
# Create your views here.

logger = logging.getLogger('magazin_ceasuri')


ZILE=["Luni", "Marti", "Miercuri", "Joi", "Vineri", "Sambata", "Duminica"]
LUNI=["Ianuarie", "Februarie", "Martie", "Aprilie", "Mai", "Iunie",
      "Iulie", "August", "Septembrie", "Octombrie", "Noiembrie", "Decembrie"]


class Accesare:
    contor=1
    def __init__(self,   ip_client, parametri={}, url=""):
        self.id= Accesare.contor
        Accesare.contor+=1
        self.ip_client=ip_client
        self.parametri=parametri
        self._url=url
        self._data=datetime.now()

    def lista_parametri(self):
        return [(nume, valoare if valoare else None) for nume, valoare in self.parametri.items()]

    def url(self):
        return self._url

    def pagina(self):
        cale=self._url.split("?")[0]
        return cale.split("/magazin_ceasuri")[-1]

    def data(self, format="%A, %d %B %Y, %H:%M:%S", ce=""):
        if ce=="zi":
            format="%A, %d %B %Y"
        elif ce=="timp":
            format="%H:%M:%S"
        format=format.replace("%A", ZILE[self._data.weekday()])
        format=format.replace("%B", LUNI[self._data.month-1])
        format=format.replace("%d", str(self._data.day))
        return self._data.strftime(format)

    def __str__(self):
        return f"""id: {self.id}
ip_client: {self.ip_client}
url: {self.url()}
pagina: {self.pagina()}
data: {self.data()}
lista_parametri: {self.lista_parametri()}"""


accesari=[]
PROPRIETATI=["id", "ip_client", "url", "parametri", "data"]


def adauga_accesare(request):
    a=Accesare(request.ip, request.GET.dict(), request.build_absolute_uri())
    accesari.append(a)
    logger.debug(f"Accesare noua: {a.url()} de la ip-ul {a.ip_client}")
    print(a)
    return a


def index(request):
    adauga_accesare(request)
    logger.info("Pagina principala a fost accesata")
    messages.info(request, "Bine ai venit la Ceasornicaria Mainov!")
    return render(request, "magazin_ceasuri/index.html")


def info(request):
    a=adauga_accesare(request)
    ce=request.GET.get("data", "")
    if ce not in ["", "zi", "timp"]:
        messages.warning(request, f"Parametrul data poate fi doar zi sau timp, nu {ce}. Se afiseaza data completa.")
    return render(request, "magazin_ceasuri/info.html",
        {
            "data": a.data(ce=ce)
        }
    )


def despre(request):
    adauga_accesare(request)
    return render(request, "magazin_ceasuri/despre.html")


def istoric(request):
    adauga_accesare(request)
    return render(request, "magazin_ceasuri/istoric.html")


def in_lucru(request):
    adauga_accesare(request)
    messages.info(request, "Aceasta pagina este in lucru si va fi disponibila in curand.")
    return render(request, "magazin_ceasuri/in_lucru.html")


def log(request):
    adauga_accesare(request)
    lista=accesari
    eroare=""
    logger.debug(f"Parametri primiti in /log: {request.GET.dict()}")
    messages.debug(request, f"Parametri primiti: {request.GET.dict()}")

    ultimele=request.GET.get("ultimele")
    if ultimele:
        if not ultimele.isdigit():
            lista=[]
            eroare="Parametrul ultimele trebuie sa fie un numar intreg"
            logger.error(f"Parametrul ultimele are o valoare invalida: {ultimele}")
            messages.error(request, f"Valoarea {ultimele} nu este un numar, nu se poate afisa nicio accesare.")
        elif int(ultimele)>len(accesari):
            eroare=f"Exista doar {len(accesari)} accesari fata de {ultimele} accesari cerute"
            logger.warning(f"S-au cerut {ultimele} accesari, dar exista doar {len(accesari)}")
            messages.warning(request, f"Ai cerut {ultimele} accesari, dar exista doar {len(accesari)}. Se afiseaza toate.")
        else:
            lista=accesari[len(accesari)-int(ultimele):]
            messages.success(request, f"Au fost afisate ultimele {ultimele} accesari.")

    iduri=[]
    for sir in request.GET.getlist("iduri"):
        for id in sir.split(","):
            if id.isdigit() and (request.GET.get("dubluri")=="true" or int(id) not in iduri):
                iduri.append(int(id))
    if iduri:
        lista=[]
        for id in iduri:
            for a in accesari:
                if a.id==id:
                    lista.append(a)

    tabel=request.GET.get("tabel")
    coloane=[]
    if tabel=="tot":
        coloane=PROPRIETATI
    elif tabel:
        coloane=[c for c in tabel.split(",") if c in PROPRIETATI]
    randuri=[]
    for a in lista:
        valori={"id": a.id, "ip_client": a.ip_client, "url": a.url(), "parametri": a.parametri, "data": a.data()}
        randuri.append([valori[c] for c in coloane])

    pagini=[a.pagina() for a in accesari]

    return render(request, "magazin_ceasuri/log.html",
        {
            "lista": lista,
            "eroare": eroare,
            "accesari": request.GET.get("accesari"),
            "nr_accesari": len(accesari),
            "parametri": list(request.GET.keys()),
            "coloane": coloane,
            "randuri": randuri,
            "cea_mai_accesata": max(pagini, key=pagini.count),
            "cea_mai_putin_accesata": min(pagini, key=pagini.count),
        }
    )


def accesare(request, id):
    adauga_accesare(request)
    gasita=None
    for a in accesari:
        if a.id==int(id):
            gasita=a
    messages.debug(request, f"S-a cautat id-ul {id} printre {len(accesari)} accesari.")
    if gasita:
        logger.info(f"S-a afisat accesarea cu id-ul {id}")
        messages.success(request, f"Accesarea cu id-ul {id} a fost gasita.")
    else:
        logger.error(f"Nu exista accesarea cu id-ul {id}")
        messages.error(request, f"Nu exista nicio accesare cu id-ul {id}.")
    return render(request, "magazin_ceasuri/accesare.html",
        {
            "accesare": gasita
        }
    )


def pagina_403(request, titlu="", mesaj_personalizat=""):
    request.session["nr_403"] = request.session.get("nr_403", 0) + 1
    logger.warning(f"Acces interzis la {request.path} de la ip-ul {request.ip}")
    if request.session["nr_403"] > settings.N_MAX_403:
        logger.critical(f"Ip-ul {request.ip} a depasit numarul maxim de pagini 403: {request.session['nr_403']}")
    return HttpResponseForbidden(render(request, "magazin_ceasuri/403.html",
        {
            "titlu": titlu,
            "mesaj_personalizat": mesaj_personalizat,
            "nr_403": request.session["nr_403"],
            "n_max": settings.N_MAX_403,
        }
    ))


def interzis(request):
    adauga_accesare(request)
    return pagina_403(request, mesaj_personalizat="Pagina /interzis este folosita doar pentru testarea erorii 403.")


def adauga_ceas(request):
    adauga_accesare(request)
    if request.method == "POST":
        form = CeasForm(request.POST)
        if form.is_valid():
            ceas = form.save(commit=False)
            ceas.pret = round(form.cleaned_data["pret_euro"] * form.cleaned_data["curs_euro"], 2)
            ceas.save()
            form.save_m2m()
            messages.success(request, f"Ceasul {ceas.nume} a fost adaugat cu pretul de {ceas.pret} lei.")
            return redirect("adauga_ceas")
    else:
        form = CeasForm()
    return render(request, "magazin_ceasuri/adauga_ceas.html", {"form": form})


def contact(request):
    adauga_accesare(request)
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            date_mesaj = form.cleaned_data
            del date_mesaj["confirmare_email"]
            ani, luni = varsta(date_mesaj.pop("data_nasterii"))
            date_mesaj["varsta"] = f"{ani} ani si {luni} luni"
            text = re.sub(" +", " ", date_mesaj["mesaj"])
            text = re.sub(r"([.?!]\s*)([a-z])", lambda m: m.group(1) + m.group(2).upper(), text)
            date_mesaj["mesaj"] = "".join(f"<p>{rand}</p>" for rand in text.splitlines() if rand.strip())
            date_mesaj["urgent"] = date_mesaj["minim_zile"] == MINIM_ZILE[date_mesaj["tip_mesaj"]]
            date_mesaj["ip"] = request.ip
            date_mesaj["data_sosire"] = datetime.now().strftime("%d.%m.%Y %H:%M:%S")

            folder = os.path.join(settings.BASE_DIR, "magazin_ceasuri", "Mesaje_nerezolvate")
            for departament in DEPARTAMENTE[1:]:
                try:
                    os.listdir(os.path.join(folder, departament))
                except FileNotFoundError:
                    os.makedirs(os.path.join(folder, departament))

            nume_fisier = f"mesaj_{int(time.time())}{'_urgent' if date_mesaj['urgent'] else ''}.json"
            with open(os.path.join(folder, date_mesaj["departament"], nume_fisier), "w", encoding="utf-8") as fisier:
                json.dump(date_mesaj, fisier, indent=4)

            messages.success(request, "Mesajul a fost trimis. Iti multumim!")
            return redirect("contact")
    else:
        form = ContactForm(initial={"cod_cerere": genereaza_cod()})
    return render(request, "magazin_ceasuri/contact.html", {"form": form})
