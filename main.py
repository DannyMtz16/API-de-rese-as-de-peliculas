import json
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import List

app = FastAPI(title="Movie Review API - Persistent Storage")

# Base de datos
DB_FILE = "reviews_db.json"

class Review(BaseModel):
    movie_title: str
    rating: int = Field(..., ge=1, le=5)
    comment: str

# --- Funciones de Ayuda (Cargar y Guardar) ---

def load_data():
    """Lee las reseñas del archivo JSON."""
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(reviews):
    """Guarda las reseñas en el archivo JSON."""
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(reviews, f, indent=4, ensure_ascii=False)

# --- Endpoints ---

@app.post("/reviews/")
def create_review(review: Review):
    # 1. Cargamos lo que ya existe
    reviews = load_data()
    # 2. Añadimos la nueva reseña (convertida a diccionario)
    reviews.append(review.model_dump())
    # 3. Guardamos en el archivo
    save_data(reviews)
    return {"message": "Reseña guardada permanentemente en el archivo JSON."}

@app.get("/reviews/")
def get_all_reviews():
    return load_data()

@app.get("/movies/{title}/rating")
def get_movie_rating(title: str):
    reviews = load_data()
    movie_ratings = [r["rating"] for r in reviews if r["movie_title"].lower() == title.lower()]
    
    if not movie_ratings:
        raise HTTPException(status_code=404, detail="Película no encontrada")
    
    average = sum(movie_ratings) / len(movie_ratings)
    return {
        "movie": title,
        "average_rating": round(average, 2),
        "total_reviews": len(movie_ratings)
    }

