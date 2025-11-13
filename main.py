from fastapi import FastAPI
from src.models.model import predecir_nuevo
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Puedes poner una lista específica si quieres restringir
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
 
app.get("/")
async def root():
    return {"message":"Bienvenido"}

@app.post("/predict")
def predecir_voto(data: dict):
    """
    Recibe datos del encuestado y devuelve la predicción.
    Ejemplo de entrada:
    {
        "age": 35,
        "tv_news_hours": 5,
        "social_media_hours": 10,
        "trust_media": 3,
        "job_tenure_years": 8
    }
    """
    prediccion = predecir_nuevo(data, k=5)
    return {"prediccion": prediccion}

