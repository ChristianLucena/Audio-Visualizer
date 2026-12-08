import pygame
import numpy as np
import subprocess
import io
import os
import sys
import imageio_ffmpeg

FFMPEG_EXE = imageio_ffmpeg.get_ffmpeg_exe()

pygame.mixer.pre_init(44100, -16, 2, 2048)
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 640, 480
PIXEL_SIZE = 20
COLS = WIDTH // PIXEL_SIZE
ROWS = (HEIGHT - PIXEL_SIZE) // PIXEL_SIZE

is_fullscreen = False
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
pygame.display.set_caption("PixelFreq - Drag & Drop Any Audio File")
clock = pygame.time.Clock()

PALETTES = [
    {
        "name": "Cyberpunk",
        "bg": (18, 18, 24),
        "grid": (34, 38, 46),
        "bass": (255, 70, 120),
        "mid": (0, 255, 170),
        "treble": (80, 180, 255),
        "peak": (255, 255, 255)
    },
    {
        "name": "Sunset",
        "bg": (28, 16, 28),
        "grid": (48, 28, 44),
        "bass": (255, 65, 85),
        "mid": (255, 165, 50),
        "treble": (255, 235, 110),
        "peak": (255, 250, 230)
    },
    {
        "name": "Matrix",
        "bg": (10, 18, 12),
        "grid": (20, 36, 24),
        "bass": (0, 140, 60),
        "mid": (0, 220, 95),
        "treble": (140, 255, 170),
        "peak": (220, 255, 230)
    },
    {
        "name": "Arctic",
        "bg": (14, 22, 34),
        "grid": (26, 38, 56),
        "bass": (60, 110, 255),
        "mid": (70, 200, 255),
        "treble": (180, 245, 255),
        "peak": (255, 255, 255)
    }
]

SUPPORTED_EXTS = (".mp3", ".wav", ".ogg", ".flac", ".m4a", ".aac", ".wma", ".aiff", ".opus")
palette_idx = 0
SKIP_SECONDS = 5.0
FFT_SIZE = 2048
FALLOFF_SPEED = 0.45
PEAK_FALL_SPEED = 0.15

BAR_X = 10
BAR_WIDTH = WIDTH - 20
BAR_HEIGHT = 10
BAR_Y = HEIGHT - BAR_HEIGHT - 5
bar_rect = pygame.Rect(BAR_X, BAR_Y, BAR_WIDTH, BAR_HEIGHT)

smooth_heights = [0.0] * COLS
peak_heights = [0.0] * COLS
hanning_window = np.hanning(FFT_SIZE)
bin_edges = np.geomspace(2, FFT_SIZE // 4, COLS + 1, dtype=int)

audio_channel = pygame.mixer.Channel(0)
raw_stereo = None
active_sound = None
play_start_ticks = 0
paused_elapsed = 0.0

def toggle_fullscreen():
    global is_fullscreen, screen
    is_fullscreen = not is_fullscreen
    flags = pygame.SCALED | pygame.FULLSCREEN if is_fullscreen else pygame.SCALED
    screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)

def get_current_time():
    if total_samples == 0:
        return 0.0
    if is_playing:
        elapsed = track_offset + ((pygame.time.get_ticks() - play_start_ticks) / 1000.0)
        return min(track_length, max(0.0, elapsed))
    return track_offset

def seek_to(target_time):
    global track_offset, active_sound, play_start_ticks
    if raw_stereo is None or total_samples == 0:
        return
    track_offset = min(track_length, max(0.0, target_time))
    audio_channel.stop()
    start_sample = int(track_offset * sample_rate)
    if start_sample < total_samples:
        sliced = np.ascontiguousarray(raw_stereo[start_sample:])
        active_sound = pygame.sndarray.make_sound(sliced)
        audio_channel.play(active_sound)
        play_start_ticks = pygame.time.get_ticks()
        if not is_playing:
            audio_channel.pause()

def load_track(filepath):
    global raw_stereo, active_sound, play_start_ticks, track_offset, is_playing
    audio_channel.stop()
    cmd = [FFMPEG_EXE, "-i", filepath, "-f", "wav", "-acodec", "pcm_s16le", "-ar", "44100", "-ac", "2", "pipe:1"]
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True)
    sound = pygame.mixer.Sound(io.BytesIO(proc.stdout))

    raw_stereo = pygame.sndarray.array(sound)
    if raw_stereo.ndim == 1:
        raw_stereo = np.column_stack((raw_stereo, raw_stereo))

    mono = raw_stereo.mean(axis=1)
    max_amp = np.max(np.abs(mono))
    if max_amp > 0:
        mono = mono / max_amp

    rate = 44100
    length = len(mono) / float(rate)
    track_offset = 0.0
    is_playing = True
    active_sound = sound
    audio_channel.play(active_sound)
    play_start_ticks = pygame.time.get_ticks()

    filename = os.path.basename(filepath)
    pygame.display.set_caption(f"PixelFreq - {filename} [{PALETTES[palette_idx]['name']}]")
    return mono, length, rate, filename

mono_samples = np.array([], dtype=np.float64)
total_samples = 0
track_length = 0.0
sample_rate = 44100
current_filename = "No File Loaded (Drag & Drop Audio)"
track_offset = 0.0
is_playing = False

script_dir = os.path.dirname(os.path.abspath(__file__))
for fname in os.listdir(script_dir):
    if fname.lower().endswith(SUPPORTED_EXTS):
        try:
            mono_samples, track_length, sample_rate, current_filename = load_track(os.path.join(script_dir, fname))
            total_samples = len(mono_samples)
            break
        except Exception:
            pass

running = True
while running:
    palette = PALETTES[palette_idx]

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.DROPFILE:
            try:
                mono_samples, track_length, sample_rate, current_filename = load_track(event.file)
                total_samples = len(mono_samples)
                smooth_heights = [0.0] * COLS
                peak_heights = [0.0] * COLS
            except Exception as e:
                print(f"Error loading '{event.file}': {e}")

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_f, pygame.K_F11):
                toggle_fullscreen()

            elif event.key == pygame.K_ESCAPE and is_fullscreen:
                toggle_fullscreen()

            elif event.key == pygame.K_SPACE and total_samples > 0:
                if is_playing:
                    track_offset = get_current_time()
                    audio_channel.pause()
                    is_playing = False
                else:
                    if track_offset >= track_length:
                        track_offset = 0.0
                        is_playing = True
                        seek_to(0.0)
                    else:
                        play_start_ticks = pygame.time.get_ticks()
                        audio_channel.unpause()
                        is_playing = True

            elif event.key == pygame.K_r and total_samples > 0:
                is_playing = True
                seek_to(0.0)

            elif event.key == pygame.K_c:
                palette_idx = (palette_idx + 1) % len(PALETTES)
                pygame.display.set_caption(f"PixelFreq - {current_filename} [{PALETTES[palette_idx]['name']}]")

            elif event.key == pygame.K_RIGHT and total_samples > 0:
                current_pos = get_current_time()
                seek_to(current_pos + SKIP_SECONDS)

            elif event.key == pygame.K_LEFT and total_samples > 0:
                current_pos = get_current_time()
                seek_to(current_pos - SKIP_SECONDS)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and total_samples > 0:
            if bar_rect.collidepoint(event.pos):
                click_ratio = (event.pos[0] - BAR_X) / BAR_WIDTH
                click_ratio = min(1.0, max(0.0, click_ratio))
                seek_to(click_ratio * track_length)

    current_time = get_current_time()

    target_heights = [0.0] * COLS
    if is_playing and total_samples > 0 and current_time < track_length:
        sample_idx = int(current_time * sample_rate)
        if sample_idx + FFT_SIZE < total_samples:
            chunk = mono_samples[sample_idx : sample_idx + FFT_SIZE] * hanning_window
            fft_mags = np.abs(np.fft.rfft(chunk))

            for col in range(COLS):
                start_bin = bin_edges[col]
                end_bin = max(start_bin + 1, bin_edges[col + 1])
                band_energy = np.mean(fft_mags[start_bin:end_bin])
                scaled = np.log1p(band_energy * 2.5) / 4.5
                target_heights[col] = min(float(ROWS), scaled * ROWS)

    for col in range(COLS):
        if target_heights[col] >= smooth_heights[col]:
            smooth_heights[col] = target_heights[col]
        else:
            smooth_heights[col] = max(0.0, smooth_heights[col] - FALLOFF_SPEED)

        if smooth_heights[col] >= peak_heights[col]:
            peak_heights[col] = smooth_heights[col]
        else:
            peak_heights[col] = max(0.0, peak_heights[col] - PEAK_FALL_SPEED)

    screen.fill(palette["bg"])

    for col in range(COLS):
        if col < COLS // 3:
            active_color = palette["bass"]
        elif col < (2 * COLS) // 3:
            active_color = palette["mid"]
        else:
            active_color = palette["treble"]

        col_height = int(smooth_heights[col])
        peak_row = int(peak_heights[col])
        energy_ratio = smooth_heights[col] / ROWS
        pad = 2 if energy_ratio > 0.65 else 4

        for row in range(ROWS):
            x = col * PIXEL_SIZE
            y = row * PIXEL_SIZE
            inverted_row = ROWS - 1 - row

            if inverted_row == peak_row and peak_row > 0:
                rect = pygame.Rect(x + 2, y + 2, PIXEL_SIZE - 4, PIXEL_SIZE - 4)
                pygame.draw.rect(screen, palette["peak"], rect)
            elif inverted_row < col_height:
                rect = pygame.Rect(x + pad, y + pad, PIXEL_SIZE - (pad * 2), PIXEL_SIZE - (pad * 2))
                pygame.draw.rect(screen, active_color, rect)
            else:
                rect = pygame.Rect(x + 2, y + 2, PIXEL_SIZE - 4, PIXEL_SIZE - 4)
                pygame.draw.rect(screen, palette["grid"], rect)

    progress = min(1.0, max(0.0, current_time / track_length)) if track_length > 0 else 0
    pygame.draw.rect(screen, palette["grid"], bar_rect)
    pygame.draw.rect(screen, palette["mid"], (BAR_X, BAR_Y, int(BAR_WIDTH * progress), BAR_HEIGHT))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()