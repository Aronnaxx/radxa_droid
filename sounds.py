import pygame
import time
import os
import random
import subprocess


class Sounds:
    def __init__(self, volume=1.0, sound_directory="./"):
        pygame.mixer.init()
        pygame.mixer.music.set_volume(volume)
        self.sounds = {}
        self.ok = True
        try:
            for file in os.listdir(sound_directory):
                if file.endswith(".wav"):
                    sound_path = os.path.join(sound_directory, file)
                    try:
                        self.sounds[file] = pygame.mixer.Sound(sound_path)
                        print(f"Loaded: {file}")
                    except pygame.error as e:
                        print(f"Failed to load {file}: {e}")
        except FileNotFoundError:
            print(f"Directory {sound_directory} not found.")
            self.ok = False
        if len(self.sounds) == 0:
            print("No sound files found in the directory.")
            self.ok = False

    def play(self, sound_name):
        if not self.ok:
            print("Sounds not initialized properly.")
            return
        if sound_name in self.sounds:
            self.sounds[sound_name].play()
            print(f"Playing: {sound_name}")
        else:
            print(f"Sound '{sound_name}' not found!")

    def play_random_sound(self):
        if not self.ok:
            print("Sounds not initialized properly.")
            return
        sound_name = random.choice(list(self.sounds.keys()))
        self.sounds[sound_name].play()

    def play_happy(self):
        self.sounds["happy1.wav"].play()

    def print_audio_devices(self):
        """Print available ALSA audio devices for debugging."""
        try:
            result = subprocess.run(['aplay', '-l'], capture_output=True, text=True)
            print("\nAvailable ALSA audio devices:")
            print(result.stdout)
        except Exception as e:
            print(f"Error listing audio devices: {e}")

    def test_speaker(self):
        """Play a test sound if available."""
        if not self.ok:
            print("Sounds not initialized properly.")
            return
        # Play the first sound found
        if self.sounds:
            sound_name = list(self.sounds.keys())[0]
            print(f"Testing speaker with: {sound_name}")
            self.sounds[sound_name].play()
            time.sleep(2)
        else:
            print("No sounds loaded for testing.")



# Example usage
if __name__ == "__main__":
    # Activate virtual environment before running this script
    # source activate_env.sh
    sound_player = Sounds(1.0, "../assets/")
    sound_player.print_audio_devices()
    time.sleep(1)
    sound_player.test_speaker()
    # Uncomment below to play happy sound in a loop
    # while True:
    #     sound_player.play_happy()
    #     time.sleep(3)
