from flask import Flask, request, jsonify
from flask_cors import CORS
from recommendations import get_movies  # Ensure recommendations.py is in the same directory

app = Flask(__name__)
CORS(app)

# Route to serve the frontend
@app.route('/')
def serve_frontend():
    # Assuming the frontend is a React app and bundled in a static directory
    return app.send_static_file(r'C:\Users\supri\Desktop\calculator-app\src\index.js')  

# Route to fetch movie recommendations
@app.route('/movies', methods=['GET'])
def home():
    # Get the movie_name from the query parameters
    movie_name = request.args.get('movie_name')
    if not movie_name:
        return jsonify({"error": "No movie name provided."}), 400

    # Call the get_movies function to fetch recommendations
    return jsonify(get_movies(movie_name))

if __name__ == "__main__":
    app.run(debug=True)
