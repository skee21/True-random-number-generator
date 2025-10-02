# 👏 Clap-Powered Randomness Generator

This project is a web application that generates high-quality random numbers by harnessing the entropy of a real-world physical event: a hand clap. While computers are deterministic and typically produce pseudo-random numbers, this tool achieves a higher degree of randomness by using a clap's unique acoustic signature and precise timing as a source of unpredictable input.

It captures audio from a user's microphone, sends it to a Python backend for analysis, and if a clap is detected, it generates a cryptographically secure random seed to produce a number. This demonstrates a unique and interactive method of moving beyond pseudo-randomness by combining physical phenomena with secure hashing algorithms.

![image](https://i.postimg.cc/YC7Nxcv4/image.png)

## ✨ Features

- **Real-time Audio Analysis**: Captures microphone input directly in the browser using the Web Audio API.
- **Clap Detection**: A Python backend analyzes the audio stream to detect sharp sounds like claps based on RMS and Peak values.
- **Secure Seed Generation**: Creates a unique SHA-256 seed from the clap's audio data and a high-resolution timestamp.
- **Instant Feedback**: The generated number and seed are displayed instantly on the web interface via WebSockets.
- **Two Modes**: Includes a web application (`app.py`) and a standalone command-line version (`main_cli.py`).

## ⚙️ How It Works

The application is divided into a frontend (the webpage) and a backend (the server), which communicate in real-time.

1.  **Audio Capture (Frontend)**: The `index.html` file uses the Web Audio API in JavaScript to request access to the user's microphone. Once granted, it captures raw audio data in small chunks.

2.  **Real-time Streaming (Socket.IO)**: Each chunk of audio data is immediately streamed to the Python backend over a Socket.IO websocket connection. This ensures low-latency communication.

3.  **Clap Detection (Backend)**: The Python server (`app.py`) receives the audio data as a NumPy array. It analyzes two metrics for each chunk:
    - **Peak Amplitude**: The loudest single point in the chunk.
    - **Root Mean Square (RMS)**: The average volume of the chunk.
    A "clap" is registered if either of these values exceeds a pre-defined `PEAK_THRESHOLD` or `RMS_THRESHOLD`.

4.  **Secure Seed Generation (Backend)**: Upon detecting a clap, the server generates a unique seed by:
    - Taking the raw bytes of the audio chunk that triggered the detection.
    - Taking the current high-resolution system time (`time.time_ns()`).
    - Hashing both of these together using the **SHA-256** algorithm. This ensures that the seed is both unpredictable and directly influenced by the physical sound event.

5.  **Random Number Generation (Backend)**: The generated hexadecimal seed is used to initialize Python's `random` module. A random integer is then generated.

6.  **Display Result (Frontend)**: The backend sends the final number and the seed used to generate it back to the frontend via Socket.IO. The webpage then updates instantly to display the new number.

## 🛠️ Technology Stack

*   **Backend**:
    *   Python
    *   Flask: Micro web framework.
    *   Flask-SocketIO: For real-time communication.
    *   NumPy: For high-performance numerical analysis of audio data.
    *   SoundDevice: Used by the standalone script for audio capture.
*   **Frontend**:
    *   HTML5 & CSS3
    *   JavaScript (ES6+)
    *   Web Audio API: For microphone access and audio processing.
*   **Communication**:
    *   Socket.IO: Enables event-based, bidirectional communication between the client and server.

## 📁 Project Structure
```
.
├── app.py                      # The main Flask & Socket.IO server application.
├── main_cli.py                 # A standalone Python script for command-line clap detection.
├── index.html                  # The frontend web interface for the user.
└── README.md                   # This file.
```

## Setup and Usage

To run this project, you will need to run the backend server and then open the frontend in your browser.
Prerequisites

    Python 3.6+

    A working microphone

    A web browser that supports the Web Audio API (e.g., Chrome, Firefox, Safari, Edge)

Backend Setup

    Clone the repository or download the files.

    Create a virtual environment (recommended):

    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`

    Install the required Python packages:

    pip install -r requirements.txt

    Run the backend server:

    python backend.py

    The server will start and listen for connections on http://0.0.0.0:5000.

Frontend Usage

    Open the index.html file in your web browser.

    Your browser will prompt you for microphone access. You must allow it for the application to work.

    Click the "Start Listening" button.

    Clap your hands! A random number will appear on the screen, along with the unique seed that was generated from your clap.

Configuration & Tuning

The sensitivity of the clap detection can be adjusted by changing the threshold constants at the top of the backend.py file.

# --- Configuration Constants (can be tuned) ---
RMS_THRESHOLD = 5e-4
PEAK_THRESHOLD = 1e-2

    If claps are not being detected: Try increasing these values slightly (e.g., RMS_THRESHOLD = 8e-4).

    If it's too sensitive (triggers on background noise): Try decreasing these values.

The same constants can be tuned in clap_seed_generator.py for the standalone script.
Technology Stack

    Backend:

        Python

        Flask: Micro web framework.

        Flask-SocketIO: For real-time communication.

        NumPy: For high-performance numerical analysis of audio data.

    Frontend:

        HTML5 & CSS3

        JavaScript (ES6+)

        Web Audio API: For microphone access and audio processing.

    Communication:

        Socket.IO: Enables event-based, bidirectional communication between the client and server.
