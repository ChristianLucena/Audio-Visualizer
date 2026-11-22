import pygame
import sys

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 640, 480
PIXEL_SIZE = 20
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PixelFreq - Week 1 Prototype")
clock = pygame.time.Clock()

BG_COLOR = (18, 18, 24)
GRID_COLOR = (40, 44, 52)
ACTIVE_COLOR = (0, 255, 170)

AUDIO_FILE = "sample.wav"

try:
    pygame.mixer.music.load(AUDIO_FILE)
    pygame.mixer.music.play()
    is_playing = True
    print(f"Playing: {AUDIO_FILE} | Press SPACE to Pause/Resume, R to Restart.")
except pygame.error as e:
    print(f"Error loading '{AUDIO_FILE}': {e}")
    print("Make sure the audio file is in the same folder as this script.")
    sys.exit()
