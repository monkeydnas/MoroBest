from django.http import HttpResponse
from .db import movies_collection

def home(request):
    movies = list(movies_collection.find())
    html = "<h1>MoroBest - Moroccan Movies WebSite</h1>"
    for m in movies:
        html += f"<p>{m.get('Title')} - {m.get('Genre')} - {m.get('Year')} - Actors: {m.get('Actors')} - Rating: {m.get('Rating')} - Views: {m.get('Views')}</p>"
    return HttpResponse(html)

def recommend(request):
    fav_type = request.GET.get("type", "")
    fav_actor = request.GET.get("actor", "")
    pipeline = [
        {
            "$addFields": {
                "score": {
                    "$add": [
                        # PILLAR 1 - Favorite Type +30
                        {"$cond": [{"$in": [fav_type, "$Genre"]}, 30, 0]},
                        # PILLAR 2 - Favorite Actor +30
                        {"$cond": [{"$in": [fav_actor, "$Actors"]}, 30, 0]},
                        # PILLAR 3 - High Rating +20
                        {"$cond": [{"$gte": ["$Rating", 7.5]}, 20, 0]},
                        # PILLAR 4 - Views +20
                        {"$cond": [{"$gte": ["$Views", 50]}, 20, 0]},
                    ]
                }
            }
        },
        {"$sort": {"score": -1}},  # Highest score first
        {"$limit": 10}  # Top 10 only
    ]

    # Python just asks MongoDB to run it
    results = list(movies_collection.aggregate(pipeline))

    html = f"<h1>Recommended for you (MongoDB Aggregation)</h1>"
    html += f"<p>Favorite Type: <b>{fav_type}</b> | Favorite Actor: <b>{fav_actor}</b></p>"
    html += "<p><a href='/'>Back to all movies</a></p>"

    for m in results:
        html += f"<p><b>{m.get('score')} pts</b> - {m.get('Title')} - {m.get('Genre')} - Actors: {m.get('Actors')} - Rating: {m.get('Rating')} - Views: {m.get('Views')}</p>"

    return HttpResponse(html)

def movie_detail(request, movie_id):
    from bson import ObjectId
    movies_collection.update_one(
        {"_id": ObjectId(movie_id)},
        {"$inc": {"Views": 1}}
    )
    movie = movies_collection.find_one({"_id": ObjectId(movie_id)})
    return HttpResponse(f"<h1>{movie.get('Title')}</h1><p>Views: {movie.get('Views')}</p><p>{movie.get('Plot')}</p>")