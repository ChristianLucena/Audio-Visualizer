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
    sound = pygame.mixer.Sound(AUDIO_FILE)
    track_length = sound.get_length()

    raw_samples = pygame.sndarray.array(sound)
    if raw_samples.ndim > 1:
        mono_samples = raw_samples.mean(axis=1)
    else:
        mono_samples = raw_samples.astype(np.float64)

    max_amp = np.max(np.abs(mono_samples))
    if max_amp > 0:
        mono_samples = mono_samples / max_amp

    sample_rate = pygame.mixer.get_init()[0]
    total_samples = len(mono_samples)
    hanning_window = np.hanning(FFT_SIZE)
    bin_edges = np.geomspace(2, FFT_SIZE // 4, COLS + 1, dtype=int)

    pygame.mixer.music.load(AUDIO_FILE)
    pygame.mixer.music.play()
    is_playing = True
    print(f"Playing: {AUDIO_FILE} ({track_length:.1f}s) | SPACE: Pause/Resume | R: Restart | LEFT/RIGHT: Skip 5s | Click Bar: Seek")
except Exception as e:
    print(f"Error loading '{AUDIO_FILE}': {e}")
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

    pos_ms = pygame.mixer.music.get_pos()
    if pos_ms == -1:
        current_time = track_length if is_playing else track_offset
    else:
        current_time = track_offset + (pos_ms / 1000.0)

    bar_heights = [0] * COLS
    if is_playing and current_time < track_length:
        sample_idx = int(current_time * sample_rate)
        if sample_idx + FFT_SIZE < total_samples:
            chunk = mono_samples[sample_idx : sample_idx + FFT_SIZE] * hanning_window
            fft_mags = np.abs(np.fft.rfft(chunk))

            for col in range(COLS):
                start_bin = bin_edges[col]
                end_bin = max(start_bin + 1, bin_edges[col + 1])
                band_energy = np.mean(fft_mags[start_bin:end_bin])
                scaled = np.log1p(band_energy * 2.5) / 4.5
                bar_heights[col] = min(ROWS, int(scaled * ROWS))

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