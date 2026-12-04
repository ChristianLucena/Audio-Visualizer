import pygame
import numpy as np
import sys

pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 640, 480
PIXEL_SIZE = 20
COLS = WIDTH // PIXEL_SIZE
ROWS = (HEIGHT - PIXEL_SIZE) // PIXEL_SIZE

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PixelFreq - Week 2 FFT Visualizer")
clock = pygame.time.Clock()

BG_COLOR = (18, 18, 24)
GRID_COLOR = (40, 44, 52)
BASS_COLOR = (255, 70, 120)
MID_COLOR = (0, 255, 170)
TREBLE_COLOR = (80, 180, 255)
BAR_BG_COLOR = (30, 33, 40)

AUDIO_FILE = "sample.mp3"
SKIP_SECONDS = 5.0
FFT_SIZE = 2048
track_offset = 0.0

BAR_X = 10
BAR_WIDTH = WIDTH - 20
BAR_HEIGHT = 10
BAR_Y = HEIGHT - BAR_HEIGHT - 5
bar_rect = pygame.Rect(BAR_X, BAR_Y, BAR_WIDTH, BAR_HEIGHT)

try:
    track_length = pygame.mixer.Sound(AUDIO_FILE).get_length()
    pygame.mixer.music.load(AUDIO_FILE)
    pygame.mixer.music.play()
    is_playing = True
    print(f"Playing: {AUDIO_FILE} ({track_length:.1f}s) | SPACE: Pause/Resume | R: Restart | LEFT/RIGHT: Skip 5s")
except pygame.error as e:
    print(f"Error loading '{AUDIO_FILE}': {e}")
    print("Make sure the audio file is in the same folder as this script.")
    sys.exit()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if is_playing:
                    pygame.mixer.music.pause()
                    is_playing = False
                else:
                    pygame.mixer.music.unpause()
                    is_playing = True
            
            elif event.key == pygame.K_r:
                track_offset = 0.0
                pygame.mixer.music.play()
                is_playing = True

            elif event.key == pygame.K_RIGHT:
                current_pos = track_offset + (pygame.mixer.music.get_pos() / 1000.0)
                track_offset = min(track_length, current_pos + SKIP_SECONDS)
                pygame.mixer.music.play(start=track_offset)
                if not is_playing:
                    pygame.mixer.music.pause()

            elif event.key == pygame.K_LEFT:
                current_pos = track_offset + (pygame.mixer.music.get_pos() / 1000.0)
                track_offset = max(0.0, current_pos - SKIP_SECONDS)
                pygame.mixer.music.play(start=track_offset)
                if not is_playing:
                    pygame.mixer.music.pause()

    screen.fill(BG_COLOR)

    for x in range(0, WIDTH, PIXEL_SIZE):
        for y in range(0, HEIGHT - PIXEL_SIZE, PIXEL_SIZE):
            rect = pygame.Rect(x, y, PIXEL_SIZE - 2, PIXEL_SIZE - 2)
            if is_playing and y == HEIGHT // 2:
                pygame.draw.rect(screen, ACTIVE_COLOR, rect)
            else:
                pygame.draw.rect(screen, GRID_COLOR, rect)

    pos_ms = pygame.mixer.music.get_pos()
    if pos_ms == -1:
        current_time = track_length if is_playing else track_offset
    else:
        current_time = track_offset + (pos_ms / 1000.0)

    progress = min(1.0, max(0.0, current_time / track_length)) if track_length > 0 else 0
    bar_height = 10
    bar_y = HEIGHT - bar_height - 5

    pygame.draw.rect(screen, BAR_BG_COLOR, (10, bar_y, WIDTH - 20, bar_height))
    pygame.draw.rect(screen, ACTIVE_COLOR, (10, bar_y, int((WIDTH - 20) * progress), bar_height))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()