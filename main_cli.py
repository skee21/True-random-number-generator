# ==============================================================================
# IMPORTS
# ==============================================================================
import sounddevice as sd  # For capturing audio from the microphone
import numpy as np        # For numerical operations on the audio data
import hashlib            # For creating a secure hash (the seed)
import time               # To add a timestamp to the hash
import sys                # To use sys.stdout.flush for immediate console output

# ==============================================================================
# CONFIGURATION CONSTANTS
# ==============================================================================
RATE = 44100                 # Sample rate in Hz (standard for audio)
CHUNK_DURATION = 0.1         # Duration of each audio chunk to process (in seconds)
CHANNELS = 1                 # Mono audio
RMS_THRESHOLD = 5e-4         # RMS threshold for detecting a clap
PEAK_THRESHOLD = 1e-2        # Peak amplitude threshold for detecting a clap

# IMPORTANT: You may need to change this index to match your microphone.
# Run a script to list devices (e.g., `print(sd.query_devices())`) to find the correct index.
DEVICE_INDEX = 2

# ==============================================================================
# CORE FUNCTION
# ==============================================================================
def generate_random_seed_from_clap():
    """
    Listens to the microphone in a loop. When a loud sound (like a clap)
    is detected, it generates a unique seed based on the sound and returns it.
    """
    print("👂 Listening for a loud sound (clap)...", flush=True)
    print("Please clap near the microphone.", flush=True)
    
    # Calculate the number of frames per chunk based on sample rate and duration.
    chunk_size = int(RATE * CHUNK_DURATION)
    
    try:
        # Open an audio input stream from the specified device.
        with sd.InputStream(
            device=DEVICE_INDEX,
            samplerate=RATE,
            channels=CHANNELS,
            dtype='float32',  # Use 32-bit floating point numbers for audio samples
            blocksize=chunk_size
        ) as stream:
            stream.start() # Start the audio stream
            # Loop indefinitely to continuously process audio.
            while True:
                try:
                    # Read a chunk of audio from the stream.
                    audio_chunk, overflowed = stream.read(chunk_size)
                    
                    if overflowed:
                        print("Warning: Audio buffer overflowed.", flush=True)
                    
                    if audio_chunk is None or audio_chunk.size == 0:
                        continue # Skip if the chunk is empty

                    # Calculate RMS and Peak values for the current chunk.
                    rms = float(np.sqrt(np.mean(audio_chunk**2)))
                    peak = float(np.max(np.abs(audio_chunk)))
                    
                    # Print the current levels to the console.
                    print(f"RMS: {rms:.6f} | Peak: {peak:.5f}", flush=True)
                    
                    # Check if the sound level exceeds the defined thresholds.
                    if peak > PEAK_THRESHOLD or rms > RMS_THRESHOLD:
                        print(f"\nClap detected! (RMS: {rms:.6f}, Peak: {peak:.5f})", flush=True)
                        
                        # If a clap is detected, create a hash.
                        hasher = hashlib.sha256()
                        hasher.update(audio_chunk.tobytes())  # Use the audio data
                        hasher.update(str(time.time_ns()).encode()) # Use the current time
                        
                        # Return the resulting hexadecimal digest as the seed.
                        return hasher.hexdigest()
                        
                except KeyboardInterrupt:
                    # Allow the user to stop the script with Ctrl+C.
                    print("\nProgram stopped by user.", flush=True)
                    return None

    except Exception as e:
        # Handle errors, such as the microphone not being available.
        print(f"Could not open input stream on device {DEVICE_INDEX}: {e}", flush=True)
        return None

# ==============================================================================
# MAIN EXECUTION BLOCK
# ==============================================================================
if __name__ == "__main__":
    """
    This block is executed when the script is run directly.
    """
    # Call the main function to start listening and get a seed.
    seed = generate_random_seed_from_clap()
    
    # If a seed was successfully generated, print it to the console.
    if seed:
        print("\nGeneration Complete!", flush=True)
        print("------------------------------------------", flush=True)
        print("Your securely generated random seed is:", flush=True)
        print(seed, flush=True)
        print("------------------------------------------", flush=True)
