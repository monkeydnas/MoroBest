from pymongo import MongoClient
client = MongoClient("mongodb://localhost:27017/")
db = client["MoroBest"]
movies_collection = db["Movie"]
users_collection = db["User"]
ratings_collection = db["Rating"]
interactions_collection = db["Interaction"]