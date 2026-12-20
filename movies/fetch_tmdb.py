import os
import time
import requests
from pymongo import MongoClient

# Look for .env in the parent folder (backend morobest\.env)
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".env")
if os.path.exists(env_path):
    with open(env_path) as f:
        for line in f:
            line = line.strip()
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                os.environ[key.strip()] = value.strip().strip('"').strip("'")

API_KEY = os.getenv("TMDB_API_KEY")
if not API_KEY:
    raise SystemExit(f"ERROR: TMDB_API_KEY not found! Checked: {env_path}")
print(f"Loaded API key starting with: {API_KEY[:4]}...")

client = MongoClient("mongodb://localhost:27017/")
db = client["MoroBest"]
movies_collection = db["Movie"]

BASE_URL = "https://api.themoviedb.org/3"
GENRE_MAP = {}

def get_genre_names(genre_ids):
    global GENRE_MAP
    if not GENRE_MAP:
        url = f"{BASE_URL}/genre/movie/list?api_key={API_KEY}"
        data = requests.get(url, timeout=10).json()
        for g in data.get("genres", []):
            GENRE_MAP[g["id"]] = g["name"]
    return [GENRE_MAP.get(gid, "Unknown") for gid in genre_ids]

def get_actors(movie_id):
    """Get top 3 actors for a movie"""
    try:
        url = f"{BASE_URL}/movie/{movie_id}/credits?api_key={API_KEY}"
        data = requests.get(url, timeout=10).json()
        cast = data.get("cast", [])
        return [actor["name"] for actor in cast[:3]]
    except Exception:
        return []

def fetch_movies():
    # Comment out the line below if you want to keep existing movies/ratings
    # movies_collection.delete_many({})
    print("Fetching movies from TMDB...")

    for page in range(1, 56):  # 55 pages x 20 movies = ~1,100 movies
        try:
            url = f"{BASE_URL}/movie/popular?api_key={API_KEY}&page={page}"
            res = requests.get(url, timeout=10)
            if res.status_code != 200:
                print(f"Page {page} failed: {res.status_code}")
                continue
            data = res.json()
        except Exception as e:
            print(f"Error on page {page}: {e}")
            continue

        for movie in data.get("results", []):
            movie_id = movie["id"]

            # Skip duplicates
            if movies_collection.find_one({"tmdb_id": movie_id}):
                continue

            actors = get_actors(movie_id)

            doc = {
                "tmdb_id": movie_id,
                "Title": movie.get("title"),
                "Year": movie.get("release_date", "")[:4],
                "Genre": get_genre_names(movie.get("genre_ids", [])),
                "Actors": actors,
                "Rating": movie.get("vote_average", 0),
                "Views": 0,
                "Plot": movie.get("overview", ""),
                "Poster": "https://image.tmdb.org/t/p/w500" + movie.get("poster_path", "") if movie.get("poster_path") else "",
            }

            movies_collection.insert_one(doc)
            print(f"[Page {page}] Saved: {doc['Title']}")

        time.sleep(0.15)  # gentle pause for TMDB rate limit

    print(f"\nDONE! Total: {movies_collection.count_documents({})} movies")

if __name__ == "__main__":
    fetch_movies()