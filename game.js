// API endpoint (will work both locally and on Railway)
const API_URL = window.location.origin;

let currentSessionId = null;

// Initialize game when modal opens
async function startGame() {
    const category = document.getElementById("categorySelect").value;
    
    if (!category) {
        alert("Please select a category!");
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/api/start-game`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ category })
        });
        
        const data = await response.json();
        currentSessionId = data.session_id;
        
        document.getElementById("gameInfo").innerHTML = `
            <p>${data.message}</p>
            <p><strong>Word length: ${data.word_length}</strong></p>
        `;
        document.getElementById("guessInput").value = "";
        document.getElementById("guessInput").focus();
        document.getElementById("message").textContent = "";
    } catch (error) {
        console.error("Error starting game:", error);
        document.getElementById("message").textContent = "Error starting game!";
    }
}

// Make a guess
async function makeGuess() {
    const guess = document.getElementById("guessInput").value.trim();
    
    if (!guess) {
        alert("Enter a guess!");
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/api/guess`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ session_id: currentSessionId, guess })
        });
        
        const data = await response.json();
        
        if (data.won) {
            document.getElementById("message").textContent = `🎉 You won! The word was "${data.word}". ${data.message}`;
            document.getElementById("guessInput").disabled = true;
            document.getElementById("guessBtn").disabled = true;
            document.getElementById("hintBtn").disabled = true;
        } else {
            document.getElementById("message").textContent = data.message;
        }
        
        document.getElementById("guessInput").value = "";
        document.getElementById("guessInput").focus();
    } catch (error) {
        console.error("Error making guess:", error);
        document.getElementById("message").textContent = "Error making guess!";
    }
}

// Get a hint
async function getHint() {
    if (!currentSessionId) {
        alert("Start a game first!");
        return;
    }
    
    try {
        const response = await fetch(`${API_URL}/api/hint`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ session_id: currentSessionId })
        });
        
        const data = await response.json();
        document.getElementById("message").textContent = `Hint: ${data.hint}`;
    } catch (error) {
        console.error("Error getting hint:", error);
        document.getElementById("message").textContent = "Error getting hint!";
    }
}

// Close game modal and reset
function closeGame() {
    currentSessionId = null;
    document.getElementById("gameModal").style.display = "none";
    document.getElementById("guessInput").disabled = false;
    document.getElementById("guessBtn").disabled = false;
    document.getElementById("hintBtn").disabled = false;
    document.getElementById("gameInfo").innerHTML = "";
    document.getElementById("message").textContent = "";
}

// Load categories when page loads
window.addEventListener("DOMContentLoaded", async () => {
    try {
        const response = await fetch(`${API_URL}/api/categories`);
        const categories = await response.json();
        const select = document.getElementById("categorySelect");
        select.innerHTML = '<option value="">-- Select a category --</option>';
        categories.forEach(cat => {
            const option = document.createElement("option");
            option.value = cat;
            option.textContent = cat.charAt(0).toUpperCase() + cat.slice(1);
            select.appendChild(option);
        });
    } catch (error) {
        console.error("Error loading categories:", error);
    }
});

// Allow Enter key to submit guess
document.addEventListener("DOMContentLoaded", () => {
    const guessInput = document.getElementById("guessInput");
    if (guessInput) {
        guessInput.addEventListener("keypress", (e) => {
            if (e.key === "Enter") makeGuess();
        });
    }
});
