from django.shortcuts import render
from django.http import HttpResponse
from datetime import datetime
# Create your views here.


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
    print(a)
    return a


def index(request):
    adauga_accesare(request)
    return render(request, "magazin_ceasuri/index.html")


def info(request):
    a=adauga_accesare(request)
    return render(request, "magazin_ceasuri/info.html",
        {
            "data": a.data(ce=request.GET.get("data", ""))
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
    return render(request, "magazin_ceasuri/in_lucru.html")


def log(request):
    adauga_accesare(request)
    lista=accesari
    eroare=""

    ultimele=request.GET.get("ultimele")
    if ultimele:
        if not ultimele.isdigit():
            lista=[]
            eroare="Parametrul ultimele trebuie sa fie un numar intreg"
        elif int(ultimele)>len(accesari):
            eroare=f"Exista doar {len(accesari)} accesari fata de {ultimele} accesari cerute"
        else:
            lista=accesari[len(accesari)-int(ultimele):]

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
    return render(request, "magazin_ceasuri/accesare.html",
        {
            "accesare": gasita
        }
    )
