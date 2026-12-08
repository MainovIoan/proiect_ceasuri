import logging

logger = logging.getLogger('magazin_ceasuri')


def get_ip(request):
    req_headers = request.META
    str_lista_ip = request.META.get('HTTP_X_FORWARDED_FOR')
    if str_lista_ip:
        return str_lista_ip.split(',')[-1].strip()
    else:
        return request.META.get('REMOTE_ADDR')


class MiddlewareNou:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # cod de procesare a cererii ....
        #putem trimite date catre functia de vizualizare; le setam ca proprietati in request
        request.ip=get_ip(request)
        # se apeleaza indirect functia de vizualizare (din views.py)
        response = self.get_response(request)
        if response.status_code == 500:
            logger.critical(f"Eroare interna de server la {request.path}")

        return response