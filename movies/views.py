from django.http import JsonResponse
from bson import ObjectId
from .db import movies_collection, ratings_collection, interactions_collection, users_collection
from collections import Counter
import json
import hashlib

def clean(movie):
    movie['_id'] = str(movie['_id'])
    return movie

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# 1. HOME
def home(request):
    movies = list(movies_collection.find())
    movies = [clean(m) for m in movies]
    return JsonResponse(movies, safe=False)

# 2. DETAIL
def movie_detail(request, movie_id):
    interactions_collection.insert_one({"movie_id": movie_id, "action": "view"})
    movies_collection.update_one({"_id": ObjectId(movie_id)}, {"$inc": {"Views": 1}})
    movie = movies_collection.find_one({"_id": ObjectId(movie_id)})
    if not movie:
        return JsonResponse({"error": "not found"}, status=404)
    return JsonResponse(clean(movie))

# 3. RECOMMEND - Automatic 4 pillars
def recommend(request):
    user_id = request.GET.get("user_id", "demo_user")
    liked_ratings = list(ratings_collection.find({"user_id": user_id, "score": {"$gte": 4}}))
    fav_type = ""
    fav_actor = ""
    if liked_ratings:
        movie_ids = []
        for r in liked_ratings:
            try:
                movie_ids.append(ObjectId(r.get("movie_id")))
            except:
                pass
        liked_movies = list(movies_collection.find({"_id": {"$in": movie_ids}}))
        all_types = []
        all_actors = []
        for m in liked_movies:
            g = m.get("Genre", [])
            if isinstance(g, str):
                g = [g]
            all_types.extend(g)
            all_actors.extend(m.get("Actors", []))
        if all_types:
            fav_type = Counter(all_types).most_common(1)[0][0]
        if all_actors:
            fav_actor = Counter(all_actors).most_common(1)[0][0]
    pipeline = [
        {"$addFields": {"score": {"$add": [
            {"$cond": [{"$in": [fav_type, "$Genre"]}, 30, 0]},
            {"$cond": [{"$in": [fav_actor, "$Actors"]}, 30, 0]},
            {"$cond": [{"$gte": ["$Rating", 7.5]}, 20, 0]},
            {"$cond": [{"$gte": ["$Views", 50]}, 20, 0]},
        ]}}},
        {"$sort": {"score": -1}},
        {"$limit": 10}
    ]
    results = list(movies_collection.aggregate(pipeline))
    results = [clean(m) for m in results]
    for m in results:
        m["fav_type_detected"] = fav_type
        m["fav_actor_detected"] = fav_actor
    return JsonResponse(results, safe=False)

# 4. RATE
def rate(request):
    if request.method == "POST":
        data = json.loads(request.body)
        ratings_collection.insert_one({
            "user_id": data["user_id"],
            "movie_id": data["movie_id"],
            "score": data["score"]
        })
        return JsonResponse({"status": "saved"})
    return JsonResponse({"error": "POST only"})

# 5. REGISTER - HERE IT IS 👇
def register(request):
    if request.method == "POST":
        data = json.loads(request.body)
        username = data.get("username")
        email = data.get("email")
        password = data.get("password")
        if users_collection.find_one({"username": username}):
            return JsonResponse({"error": "Username already exists"}, status=400)
        users_collection.insert_one({
            "username": username,
            "email": email,
            "password": hash_password(password)
        })
        return JsonResponse({"status": "registered", "username": username})
    return JsonResponse({"error": "POST only"})

# 6. LOGIN - HERE IT IS 👇
def login(request):
    if request.method == "POST":
        data = json.loads(request.body)
        username = data.get("username")
        password = data.get("password")
        user = users_collection.find_one({"username": username})
        if not user:
            return JsonResponse({"error": "User not found"}, status=404)
        if user["password"] == hash_password(password):
            return JsonResponse({
                "status": "logged in",
                "username": username,
                "user_id": str(user["_id"])
            })
        else:
            return JsonResponse({"error": "Wrong password"}, status=401)
    return JsonResponse({"error": "POST only"})