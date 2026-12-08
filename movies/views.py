from django.http import HttpResponse
from .db import movies_collection

def home(request):
    movies = list(movies_collection.find())
    html = "<h1>MoroBest - Moroccan Movies WebSite</h1>"
    for m in movies:
        html += f"<p>{m.get('title')} - {m.get('Genre')} - {m.get('Year')}</p>"
    return HttpResponse(html)