import requests
from pymongo import MongoClient
import os
if os.path.exists(".env"):
    with open(".env") as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                key, value = line.strip().split("=", 1)
                os.environ[key] = value

API_KEY = os.getenv("TMDB_API_KEY")

client = MongoClient("mongodb://localhost:27017/")
db = client["MoroBest"]
movies_collection = db["Movie"]

BASE_URL = "https://api.themoviedb.org/3"

def get_actors(movie_id):
    """Get top 3 actors for a movie"""
    url = f"{BASE_URL}/movie/{movie_id}/credits?api_key={API_KEY}"
    data = requests.get(url).json()
    cast = data.get("cast", [])
    return [actor["name"] for actor in cast[:3]]

def fetch_movies():
    movies_collection.delete_many({})
    print("Old movies cleared...")

    for page in [1, 2, 3]:
        url = f"{BASE_URL}/movie/popular?api_key={API_KEY}&page={page}"
        data = requests.get(url).json()
        
        for movie in data.get("results", []):
            movie_id = movie["id"]
            
            actors = get_actors(movie_id)
            
            doc = {
                "tmdb_id": movie_id,
                "Title": movie.get("title"),
                "Year": movie.get("release_date", "")[:4],  
                "Genre": [], 
                "Actors": actors,  
                "Rating": movie.get("vote_average", 0),  
                "Views": 0,  
                "Plot": movie.get("overview", ""),
                "Poster": "https://image.tmdb.org/t/p/w500" + movie.get("poster_path", "") if movie.get("poster_path") else "",
            }
            
            doc["Genre"] = get_genre_names(movie.get("genre_ids", []))
            
            movies_collection.insert_one(doc)
            print(f"Saved: {doc['Title']} - {doc['Genre']} - Actors: {doc['Actors']} - Rating: {doc['Rating']}")

    print(f"\nDONE! Total: {movies_collection.count_documents({})} movies")

# Helper to convert genre IDs to names
GENRE_MAP = {}
def get_genre_names(genre_ids):
    global GENRE_MAP
    if not GENRE_MAP:
        url = f"{BASE_URL}/genre/movie/list?api_key={API_KEY}"
        data = requests.get(url).json()
        for g in data.get("genres", []):
            GENRE_MAP[g["id"]] = g["name"]
    return [GENRE_MAP.get(gid, "Unknown") for gid in genre_ids]

if __name__ == "__main__":
    fetch_movies()


