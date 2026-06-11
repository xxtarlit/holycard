from flask import Flask, jsonify, request, send_from_directory
import random
import os

app = Flask(__name__, static_folder='.', static_url_path='')

# Simple CORS headers manually
@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Methods'] = 'GET, POST, OPTIONS'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    return response

# Game categories and words
CATEGORIES = {
    "fruits": ["apple", "banana", "orange", "grape", "strawberry", "raspberry", "pineapple", "peach", "watermelon", "guava", "kiwi", "mango", "papaya", "pear", "plum", "pomegranate", "fig", "lychee", "coconut", "avocado"],
    "animals": ["lion", "tiger", "bear", "elephant", "giraffe", "zebra", "monkey", "gorilla", "kangaroo", "panda"],
    "famous people": ["albert einstein", "michael jackson", "madonna", "brad pitt", "juice wrld", "donald trump", "anya taylor joy"],
    "countries": ["united states", "canada", "mexico", "brazil", "argentina", "chile", "peru", "colombia", "venezuela", "japan", "france", "philippines", "italy", "germany", "spain", "australia", "india", "china", "russia"],
    "sports": ["soccer", "basketball", "tennis", "baseball", "football", "hockey", "golf", "swimming", "boxing", "volleyball"],
    "anime": ["naruto", "one piece", "attack on titan", "demon slayer", "my hero academia", "fullmetal alchemist", "death note", "dragon ball z", "bleach", "fairy tail", "sword art online", "tokyo ghoul", "one punch man", "hunter x hunter", "cowboy bebop", "steins gate", "code geass", "clannad", "your lie in april", "toradora", "mushoku tensei", "re zero", "konosuba", "overlord", "the rising of the shield hero", "the promised neverland", "erased", "mob psycho 100", "the ancient magus bride", "the devil is a part-timer", "the irregular at magic high school", "the quintessential quintuplets", "the seven deadly sins", "the god of high school", "the misfit of demon king academy", "the faraway paladin", "the hidden dungeon only i can enter", "no game no life"],
}

# In-memory game sessions (in production, use a database)
game_sessions = {}

@app.route("/api/categories", methods=["GET"])
def get_categories():
    """Return available categories"""
    return jsonify(list(CATEGORIES.keys()))

@app.route("/api/start-game", methods=["POST"])
def start_game():
    """Start a new game"""
    data = request.json
    category = data.get("category", "").lower()
    
    if category not in CATEGORIES:
        return jsonify({"error": "Invalid category"}), 400
    
    word = random.choice(CATEGORIES[category])
    session_id = str(random.randint(100000, 999999))
    
    game_sessions[session_id] = {
        "word": word,
        "category": category,
        "hint_level": 0,
        "guesses": []
    }
    
    return jsonify({
        "session_id": session_id,
        "word_length": len(word),
        "first_letter": word[0],
        "message": f"The word has {len(word)} letters. The first letter is: {word[0]}"
    })

@app.route("/api/guess", methods=["POST"])
def make_guess():
    """Make a guess"""
    data = request.json
    session_id = data.get("session_id")
    guess = data.get("guess", "").lower()
    
    if session_id not in game_sessions:
        return jsonify({"error": "Invalid session"}), 400
    
    game = game_sessions[session_id]
    word = game["word"]
    
    if guess == word:
        hint_level = game["hint_level"]
        if hint_level == 0:
            message = "cheater?"
        elif hint_level <= 1:
            message = "lucky guess."
        elif hint_level <= 3:
            message = "you know ball."
        elif hint_level <= 6:
            message = "you're pretty bad, but you got it."
        else:
            message = "wow really? you needed this many hints. you don't know ball."
        
        del game_sessions[session_id]
        return jsonify({"won": True, "message": message, "word": word})
    else:
        game["guesses"].append(guess)
        return jsonify({"won": False, "message": "Wrong guess, try again."})

@app.route("/api/hint", methods=["POST"])
def get_hint():
    """Get a hint"""
    data = request.json
    session_id = data.get("session_id")
    
    if session_id not in game_sessions:
        return jsonify({"error": "Invalid session"}), 400
    
    game = game_sessions[session_id]
    word = game["word"]
    hint_level = game["hint_level"]
    hint_level += 1
    game["hint_level"] = hint_level
    
    hint_messages = {
        1: f"The word ends with: {word[-1]}",
        2: f"The second letter is: {word[1]}" if len(word) > 1 else "N/A",
        3: f"The third letter is: {word[2]}" if len(word) > 2 else "N/A",
        4: f"The fourth letter is: {word[3]}" if len(word) > 3 else "N/A",
        5: f"The fifth letter is: {word[4]}" if len(word) > 4 else "N/A",
        6: f"The sixth letter is: {word[5]}" if len(word) > 5 else "N/A",
        7: f"The 7th letter is: {word[6]}" if len(word) > 6 else "N/A",
        8: f"The 8th letter is: {word[7]}" if len(word) > 7 else "N/A",
        9: f"Letters 8-9: {word[7:9]}" if len(word) > 8 else "N/A",
    }
    
    hint_text = hint_messages.get(hint_level, "You donkey, no more hints.")
    return jsonify({"hint": hint_text, "hint_level": hint_level})

@app.route("/", methods=["GET"])
def serve_index():
    """Serve the index.html"""
    return send_from_directory('.', 'index.html')

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=False, host="0.0.0.0", port=port)
