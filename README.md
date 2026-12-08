Demo Video: <URL https://youtu.be/9xPaBcPBCG0

GitHub Repo: <URL https://github.com/ChristianLucena/Audio-Visualizer

**Audio_Visualizer** is an interactive Python desktop application that transforms audio files into real-time, retro pixel-art visuals. Built at the intersection of digital arts and signal processing, the program analyzes sound waves 60 times per second and translates audio energy into dynamic grids of color, movement, and scale. Whether playing electronic beats, acoustic instruments, or vocal tracks, PixelFreq turns everyday listening into a responsive visual performance.

### How It Works & Features
* **Multi-Format Drag-and-Drop Loading:** Users can drag and drop almost any audio file (`.mp3`, `.wav`, `.ogg`, `.flac`, `.m4a`, `.aac`, `.wma`, `.aiff`, `.opus`) directly onto the application window. The program automatically decodes the audio in memory via FFmpeg without creating temporary files on disk.
* **Real-Time FFT Frequency Analysis:** Using NumPy's Fast Fourier Transform (`rfft`) and logarithmic frequency binning, each frame splits the live audio stream into 32 columns—mapping low bass frequencies to the left, mid-range tones to the center, and high treble pitches to the right.
* **Smooth Physics & Dynamic Scaling:** Active columns rise immediately with beat spikes and glide downward with smooth gravity falloff, leaving falling white peak-cap pixels behind. Loud energy bursts also reduce pixel padding so blocks visually swell on beat.
* **Switchable Color Palettes:** Pressing `C` cycles through four built-in visual themes (**Cyberpunk**, **Sunset**, **Matrix**, and **Arctic**) and updates the window title bar with the active track and theme name.
* **Interactive Playback & Fullscreen Mode:** Users can pause/resume (`SPACE`), restart (`R`), skip backward or forward by 5 seconds (`LEFT`/`RIGHT` arrows), click anywhere along the bottom progress bar to seek, or toggle crisp scaled fullscreen mode (`F`, `F11`, or `ESC`).

### Repository Structure
* `src/project.py` — The main Python application containing the FFmpeg audio decoder, NumPy FFT frequency analyzer, audio playback/seeking engine, and Pygame pixel-art rendering loop.
* `requirements.txt` — Lists the required third-party Python dependencies (`pygame-ce`, `numpy`, and `imageio-ffmpeg`) needed to install and run the visualizer.
* `proposal.md` — The initial project proposal outlining early goals, challenges, and weekly development milestones.
* `README.md` — Project documentation, setup instructions, controls reference, and architectural overview.

### Setup & Installation
1. Clone this repository and navigate to the project root folder:
   ```bash
   git clone <URL to your public GitHub repository>
   cd Audio-Visualizer
   ```
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the visualizer:
   ```bash
   python src/project.py
   ```
4. Drag and drop any supported audio file onto the window to begin.

### Controls Reference

| Key / Action | Function |
| :--- | :--- |
| **Drag & Drop File** | Load and immediately play any supported audio file |
| **`SPACE`** | Pause or resume playback |
| **`R`** | Restart the current track from the beginning |
| **`LEFT` / `RIGHT` Arrows** | Rewind or fast-forward by 5 seconds |
| **Left-Click Progress Bar** | Seek directly to the clicked timestamp |
| **`C`** | Cycle color palettes (Cyberpunk, Sunset, Matrix, Arctic) |
| **`F` / `F11`** | Toggle scaled fullscreen mode |
| **`ESC`** | Exit fullscreen mode |

### Design Considerations & Challenges
One of the primary technical challenges was supporting multiple audio formats and reliable timestamp seeking without external system installations. Native Pygame audio playback restricts seeking on certain uncompressed or in-memory streams, so the audio engine was designed to decode files via `imageio-ffmpeg` into raw NumPy stereo arrays and slice samples directly in memory on seek events. This guarantees frame-accurate synchronization between the sound and the 60 FPS visual grid across every file format.

### Future Improvements
* **Additional Visual Modes:** Adding selectable visualizer layouts beyond vertical frequency bars, such as circular radial pixel waves or falling pixel rain.
* **Live Microphone Input:** Allowing real-time audio capture from a system microphone or loopback device to visualize live instruments and streaming audio.
* **Custom Palette Editor:** Letting users save custom RGB color themes or adjust bar sensitivity and falloff speed directly inside the app.