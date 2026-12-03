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

AUDIO_FILE = "sample.mp3"
SKIP_SECONDS = 5.0
track_offset = 0.0

try:
    pygame.mixer.music.load(AUDIO_FILE)
    pygame.mixer.music.play()
    is_playing = True
    print(f"Playing: {AUDIO_FILE} | SPACE: Pause/Resume | R: Restart | LEFT/RIGHT: Skip 5s")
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
                track_offset = current_pos + SKIP_SECONDS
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
        for y in range(0, HEIGHT, PIXEL_SIZE):
            rect = pygame.Rect(x, y, PIXEL_SIZE - 2, PIXEL_SIZE - 2)
            if is_playing and y == HEIGHT // 2:
                pygame.draw.rect(screen, ACTIVE_COLOR, rect)
            else:
                pygame.draw.rect(screen, GRID_COLOR, rect)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()