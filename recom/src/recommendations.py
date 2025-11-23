import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from flask import jsonify
import re
import os

current_dir = os.path.dirname(os.path.abspath(__file__))

movies_file_path = os.path.join(current_dir, 'data', 'tmdb_5000_movies.csv')

movies_info = pd.read_csv(movies_file_path)

def clean(title):
    return re.sub("[^a-zA-Z0-9 ]", "", title)

movies_info["clean"] = movies_info["title"].apply(clean)

movies_info["index"] = range(0, len(movies_info))


vectorizer = TfidfVectorizer(ngram_range=(1, 2))
feature_vectors = vectorizer.fit_transform(movies_info["clean"])

similarity = cosine_similarity(feature_vectors)


def search(title):
    title = clean(title)
    query_vec = vectorizer.transform([title])
    similarity_scores = cosine_similarity(query_vec, feature_vectors).flatten()
    indices = np.argpartition(similarity_scores, -5)[-5:]
    results = movies_info.iloc[indices][::-1]
    return results

def find_recommendation(n):
    suggested_movies = []
    similarity_score = list(enumerate(similarity[n]))
    sorted_similar_movies = sorted(similarity_score, key=lambda x: x[1], reverse=True)
    print('Movies suggested for you:\n')

    for i, movie in enumerate(sorted_similar_movies[:30], start=1):
        index = movie[0]
        title_from_index = movies_info[movies_info.index == index]['title'].values[0]
        suggested_movies.append(title_from_index)
    
    return suggested_movies


def get_movies(movie_name):
    print("in get_movies", movie_name)
    # Ensure the movie exists
    if movie_name in movies_info['title'].values:
        # Search for the movie
        result = search(movie_name)
        n = result["index"].values[0]  # Get the first index
        
        # Get the genres of the searched movie
        movie_genres = movies_info.loc[n, 'genres']
        
        # Parse genres into a list
        movie_genres_list = [genre['name'] for genre in eval(movie_genres)]
        
        # Filter movies to only those matching the genres
        filtered_movies = movies_info[movies_info['genres'].apply(
            lambda x: any(genre['name'] in movie_genres_list for genre in eval(x))
        )]
        
        # Create new feature vectors for filtered movies
        filtered_clean_titles = filtered_movies["clean"].tolist()
        filtered_indices = filtered_movies["index"].tolist()
        
        if not filtered_clean_titles:
            return jsonify({"error": "No movies found in matching genres."}), 404
        
        filtered_vectors = vectorizer.transform(filtered_clean_titles)
        
        # Recalculate similarity within the filtered set
        query_vec = vectorizer.transform([clean(movie_name)])
        similarity_scores = cosine_similarity(query_vec, filtered_vectors).flatten()
        indices = np.argpartition(similarity_scores, -50)[-50:]
        recommendations = filtered_movies.iloc[indices].sort_values(
            by='popularity', ascending=False
        )["title"].tolist()
        
        return recommendations
    else:
        return jsonify({"error": "Movie not found in the dataset."}), 404
