import React, { useState } from "react";
import "./App.css";

function App() {
  const [movieName, setMovieName] = useState("");
  const [movies, setMovies] = useState([]);
  const [error, setError] = useState("");

  const getRecommendations = async () => {
    if (!movieName.trim()) {
      setError("Please enter a movie name!");
      setMovies([]);
      return;
    }

    try {
      // Fetch recommendations from the Flask backend
      const response = await fetch(
        `http://127.0.0.1:5000/movies?movie_name=${encodeURIComponent(movieName)}`
      );

      if (!response.ok) {
        throw new Error("Failed to fetch recommendations from the server!");
      }

      const recommendedMovies = await response.json();

      if (recommendedMovies && recommendedMovies.length > 0) {
        // Fetch posters for each recommended movie from the TMDB API
        const promises = recommendedMovies.map(async (movieTitle) => {
          const tmdbResponse = await fetch(
            `https://api.themoviedb.org/3/search/movie?api_key=589c7026a27b5e05cc829db6b70a4075&query=${encodeURIComponent(
              movieTitle
            )}`
          );
          const tmdbData = await tmdbResponse.json();

          if (tmdbData && tmdbData.results && tmdbData.results.length > 0) {
            const movie = tmdbData.results[0]; // Use the first result
            return {
              title: movieTitle,
              poster_path: movie.poster_path,
            };
          } else {
            return {
              title: movieTitle,
              poster_path: null, // No poster available
            };
          }
        });

        const moviesWithPosters = await Promise.all(promises);
        setMovies(moviesWithPosters);
        setError("");
      } else {
        setMovies([]);
        setError("No recommendations found!");
      }
    } catch (err) {
      setError(err.message);
      setMovies([]);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <h1 className="plain-title">🎬 Movie Recommendation System</h1>
      </header>

      <main className="main">
        <div className="search-bar-container">
          <input
            type="text"
            placeholder="Search for a movie..."
            value={movieName}
            onChange={(e) => setMovieName(e.target.value)}
            className="search-bar"
          />
          <button onClick={getRecommendations} className="recommend-button">
            Get Recommendations
          </button>
        </div>
        <div className="recommendations">
          {error && <p className="error">{error}</p>}
          {movies.length > 0 && (
            <div className="movie-grid">
              {movies.map((movie, index) => (
                <div key={index} className="movie-card">
                  <img
                    src={
                      movie.poster_path
                        ? `https://image.tmdb.org/t/p/w500${movie.poster_path}`
                        : "https://via.placeholder.com/500x750?text=No+Image"
                    }
                    alt={movie.title}
                    className="movie-poster"
                  />
                  <p className="movie-title">{movie.title}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

export default App;
