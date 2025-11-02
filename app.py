from flask import Flask, render_template, request
import pickle
import requests
import certifi
import os

app = Flask(__name__)

# Load data
movies = pickle.load(open(r'd:\complete machine learning\python\MYNEWENV\model\movie_list.pkl', 'rb'))
similarity = pickle.load(open(r'd:\complete machine learning\python\MYNEWENV\model\similarity.pkl', 'rb'))

# --- TMDB Poster Fetcher ---
def fetch_poster(movie_id):
    url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=1b10a038af232555fa12e3c61eb721fb&language=en-US"
    try:
        response = requests.get(url, verify=certifi.where(), timeout=10)
        response.raise_for_status()
        data = response.json()
        poster_path = data.get('poster_path')
        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path
        else:
            return "https://via.placeholder.com/500x750?text=No+Image"
    except Exception as e:
        print("Error fetching poster:", e)
        return "https://via.placeholder.com/500x750?text=Error"

# --- Recommendation Function ---
def recommend(movie):
    index = movies[movies['title'] == movie].index[0]
    distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
    recommended_movie_names = []
    recommended_movie_posters = []

    for i in distances[1:6]:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movie_names.append(movies.iloc[i[0]].title)
        recommended_movie_posters.append(fetch_poster(movie_id))

    return recommended_movie_names, recommended_movie_posters

# --- Flask Routes ---
@app.route("/", methods=["GET", "POST"])
def home():
    movie_list = movies['title'].values
    recommendations = []
    posters = []
    selected_movie = ""  # store selected movie

    if request.method == "POST":
        selected_movie = request.form.get("movie_name")
        recommendations, posters = recommend(selected_movie)

    return render_template(
        "index.html",
        movie_list=movie_list,
        recommendations=recommendations,
        posters=posters,
        zipped=zip(recommendations, posters),
        selected_movie=selected_movie  # send to HTML
    )


if __name__ == "__main__":
    # Run Flask on localhost:5000
    app.run(debug=True)
