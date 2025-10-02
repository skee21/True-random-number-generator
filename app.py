# ==============================================================================
# IMPORTS
# ==============================================================================
import numpy as np  # For numerical operations, especially on audio data arrays
import hashlib      # For creating a secure hash (seed) from the audio data
import time         # To add a timestamp to the hash for more entropy
import random       # To generate a random number using the created seed

from flask import Flask                  # The core web framework
from flask_socketio import SocketIO      # For real-time, bidirectional communication
from flask_cors import CORS              # To handle Cross-Origin Resource Sharing

# ==============================================================================
# CONFIGURATION CONSTANTS
# ==============================================================================
# These values determine the sensitivity of the clap detection.
# You might need to adjust them based on your microphone and environment.

# Root Mean Square (RMS) threshold: Detects sustained volume.
RMS_THRESHOLD = 5e-4
# Peak amplitude threshold: Detects sudden, sharp sounds like a clap.
PEAK_THRESHOLD = 1e-2

# ==============================================================================
# FLASK APP & SOCKETIO INITIALIZATION
# ==============================================================================
app = Flask(__name__)
# Allow requests from any origin. This is useful for development but might be
# restricted in a production environment for security.
CORS(app)
# Wrap the Flask app with SocketIO to enable real-time websocket functionality.
socketio = SocketIO(app, cors_allowed_origins="*")

print("Backend server initialized.")

# ==============================================================================
# SOCKETIO EVENT HANDLERS
# ==============================================================================

@socketio.on('connect')
def handle_connect():
    """
    This function is triggered when a new client connects to the server.
    """
    print("Client connected successfully.")

@socketio.on('disconnect')
def handle_disconnect():
    """
    This function is triggered when a client disconnects from the server.
    """
    print("Client disconnected.")

@socketio.on('audio_data')
def handle_audio_data(audio_data):
    """
    This is the core function of the server. It receives a chunk of audio data
    from the client, analyzes it for a clap, and if one is detected, generates
    a random number and sends it back.
    """
    # 1. CONVERT & ANALYZE AUDIO
    # The incoming data is a list of floats; convert it to a NumPy array for efficient calculation.
    audio_chunk = np.array(audio_data, dtype=np.float32)

    # Calculate the Root Mean Square (RMS) of the audio chunk to measure its average power.
    rms = float(np.sqrt(np.mean(audio_chunk**2)))
    # Find the maximum absolute value in the chunk to identify the peak amplitude.
    peak = float(np.max(np.abs(audio_chunk)))
    
    # Optional: Log the incoming audio levels to the server console for debugging.
    # print(f"Received audio chunk - RMS: {rms:.6f} | Peak: {peak:.5f}")

    # 2. DETECT CLAP
    # A clap is detected if either the peak or the RMS value exceeds its respective threshold.
    if peak > PEAK_THRESHOLD or rms > RMS_THRESHOLD:
        print(f"Clap detected! (RMS: {rms:.6f}, Peak: {peak:.5f})")
        
        # 3. GENERATE SEED
        # Create a SHA-256 hash object.
        hasher = hashlib.sha256()
        # Feed the raw audio data into the hash. This makes the seed dependent on the sound itself.
        hasher.update(audio_chunk.tobytes())
        # Add the current time in nanoseconds to the hash. This ensures two identical claps
        # will still produce different seeds.
        hasher.update(str(time.time_ns()).encode())
        # Finalize the hash to get a unique hexadecimal string (the seed).
        random_seed = hasher.hexdigest()
        
        # 4. USE THE SEED TO GENERATE A RANDOM NUMBER
        # Initialize Python's pseudo-random number generator (PRNG) with the new seed.
        # This makes the subsequent random number generation deterministic based on the seed.
        random.seed(random_seed)
        
        # Generate a random integer between 1 and 100 (inclusive).
        generated_number = random.randint(1, 100)
        
        # 5. SEND DATA BACK TO CLIENT
        # Emit a 'random_number' event to the client.
        # The payload is a dictionary containing the number and the seed that was used to generate it.
        socketio.emit('random_number', {
            'number': generated_number,
            'seed_used': random_seed
        })
        print(f"Generated number {generated_number} and sent to client.")

# ==============================================================================
# MAIN EXECUTION BLOCK
# ==============================================================================
if __name__ == '__main__':
    """
    This block runs only when the script is executed directly (not imported).
    It starts the Flask development server with SocketIO support.
    """
    print("Starting Flask server with Socket.IO...")
    # Run the app on port 5000, accessible from any IP on the network ('0.0.0.0').
    # `debug=True` enables auto-reloading when code changes are saved.
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
