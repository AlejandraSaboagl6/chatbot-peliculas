""" 
Imagian que esta API es una boblioteca de peliculas:
la funcion load_movis() es como una bobliotecario que carga el catalogo de 
libros(peliculas)cuando se abre la boblioteca.
la funcion get_mpovis()muestra todo el catalogo cunado algien lo pide.
la funcion get_mivie(id)es como si alguien preguntara por una libro es pecifico
por su codigo de identificacion
la fancion chatbot (query) es un asistente que busca linros segun palabra claves y sinomino.
la funcion get_movies_by_category (cagory)ayuda a encontrar peliculas segun su
genero (accion,comedia ,etc).

"""

# Importamos las herraamientas necesarias para costruir nuestra API
from fastapi import FastAPI,HTTPException # fastAPI nos ayuda a crear la API , HTTPException maneja errores.
from fastapi.responses import HTMLResponse,JSONResponse # HTMLresponse para paginas web, JSONResponse para respuestas en formato JSON.
import pandas as pd #pandas nos permite manejar datos en tablas ccomo si fuera un exel.
import nltk #NLTK es una libreria para procesar texto y analizar palabras.
from nltk.tokenize import word_tokenize # se usa para dividir un texto en palabras individuales.
from nltk.corpus import wordnet #nos ayuda a encontrar sinonimos de palabras.

# indicamos la ruta donde NLTK buscara los datos descargados en nuestro computador .

nltk.data.path.append("C:/Users/aleja/AppData/Local/Python/pythoncore-3.14-64/Lib/site-packages")

# Descargamos las herramientas nesesarias de NLTK para el analisis de palabras.
nltk.download("punkt") # Paquete para encontrar sinonimos de palabras.
nltk.download("wordnet") # Paquete para encontrar sinonimos de palabras en ingles.

# Funcion para cargas las peliculas desde un archivo CSV
def load_movies():
    # leemos el archivo que contiene inf de peliculas y selecciopnamos las columnas mas importantes
    df = pd.read_csv("Dataset/netflix_titles.csv")[["show_id","title","release_year","listed_in","rating","description"]]
    
    # Renombramos las columnas para que sean mas faciles de entender 
    df.columns = ["id" , "title" , "year" , "genres" , "rating" , "overview"]
    
    # Llenamos los espacios vacios con texto vacio y convertimos los datos en una lista de diccionarios
    return df.fillna("").to_dict(orient="records")

#cargamos las peliculas al iniciar la API para no leer el archivo cada vez que alguien pregunte por ellas.
movies_list = load_movies()

#Funcion para encontrar sinonimos de uan palabra 
def get_synonyms(word):
    # Usamos wordNet para obtener distintas palabras que singnifican lo mismo.
    return{lemma.name().lower() for syn in wordnet.synsets(word) for lemma in syn.lemmas()}

# creamos la aplicacion FastAPI , que sera el motor de nuestra API
#Esto inicia la API con nonbre y una version
app = FastAPI(title="Mi aplicacion de Peliculas",version="1.0.0")
    
    #Ruta de inicio : cuando alguien entra a la API sin especificar nada , vera un mensaje de bienvenida .
@app.get("/", tags=["Home"])
def home():
    # Mensaje de Bienvenida en el navegador
    return HTMLResponse("<h1>Bienvenido a la API de Peliculas<h1>")

# Lista de Peliculas
# Ruta peliculas 
#Ruta para obtener todas las pelis
@app.get("/movies",tags=["Movies"])
def get_movies():
    #si hay pelis,las emviamos , Si no , mostramos error
    return movies_list or HTTPException(status_code=500,detail="No hay peliculas disponibles")

# Ruta para una pelicula especifica segun ID
@app.get("/movies/{id}", tags=["Movies"])
def get_movie(id: str):
    # Buscamos la lista de peliculas la que tenga el mismi ID
    return next ((m for m in movies_list if m ["id"] == id),{"detalle": "pelicula no encontrada"})
    
    # Ruta chatbot que responde con peliculas segun palabras clave
@app.get("/chatbot", tags=["Chatbot"])
def chatbot(query: str):
    
# Dividimos la consulta en palabras
    query_words = word_tokenize(query.lower())
    
# Buscamos sinónimos
    synonyms = {word for q in query_words for word in get_synonyms(q)} | set(query_words)
    
 # Filtramos las películas buscando coincidencias en la categoria
    results = [m for m in movies_list if any(s in m["genres"].lower() for s in synonyms)]
    
 # Si encontramos películas enviamos la respuesta
    return JSONResponse(content={
        "respuesta": "aqui tienes algunas peliculas relacionadas." if results else "no encontre peliculas en esa categoria.",
        "peliculas": results
    })

# Ruta para buscar peliculas por categoria
@app.get("/movies/category/{category}", tags=["Movies"])
def get_movies_by_category(category: str):

    results = [m for m in movies_list if category.lower() in m["genres"].lower()]

    return JSONResponse(content={
        "respuesta": "aqui tienes algunas peliculas relacionadas." if results else "no encontre peliculas en esa categoria.",
        "peliculas": results
    })