from django.core.wsgi import get_wsgi_application

from runtime import configure

configure()
application = get_wsgi_application()
