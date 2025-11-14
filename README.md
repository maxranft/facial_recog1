# Facial Recognition System MVP

A localized facial recognition system that runs entirely on macOS, using the webcam to detect and recognize faces in real-time.

## Features

- **Real-time Face Detection**: Detect multiple faces in live video feed
- **Face Registration**: Register new faces with names
- **Face Recognition**: Recognize registered faces in real-time
- **Persistent Storage**: SQLite database stores face encodings between sessions
- **Performance Optimized**: Frame skipping and downscaling for smooth operation

## Tech Stack

- Python 3.9+
- OpenCV for camera access and video processing
- face_recognition library for face detection and encoding
- SQLite for persistent storage
- NumPy for numerical operations

## Installation

### 1. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: The `face-recognition` library requires `dlib`, which may need additional setup on macOS:

```bash
# Install cmake if not already installed
brew install cmake

# Then install dependencies
pip install -r requirements.txt
```

### 3. Camera Permissions

On macOS, you may need to grant camera permissions:
- System Preferences → Security & Privacy → Camera
- Allow your terminal/IDE to access the camera

## Usage

### Run the Application

```bash
python main.py
```

### Controls

- **'r'** - Register a new face (prompts for name in terminal)
- **'s'** - Show system statistics
- **'q'** - Quit application

### Registering a Face

1. Position yourself (or the person) in front of the camera
2. Ensure only **one face** is visible in the frame
3. Press **'r'** to register
4. Enter the person's name when prompted
5. The face will be saved to the database

### Recognition

- Registered faces will be displayed with a **green box** and name
- Unknown faces will be displayed with a **red box** and "Unknown" label
- Confidence scores are shown for recognized faces

## Project Structure

```
facial-recognition-mvp/
├── main.py                 # Main application entry
├── face_detector.py        # Face detection and recognition logic
├── face_encoder.py         # Face encoding generation
├── database.py             # SQLite database operations
├── camera.py               # Camera capture handling
├── config.py               # Configuration settings
├── requirements.txt        # Dependencies
├── data/
│   └── faces.db           # SQLite database (created automatically)
└── README.md              # This file
```

## Configuration

Edit `config.py` to adjust settings:

- `RECOGNITION_THRESHOLD`: Lower = stricter matching (default: 0.6)
- `CAMERA_INDEX`: Camera device index (default: 0)
- `FRAME_WIDTH` / `FRAME_HEIGHT`: Camera resolution
- `FRAME_SKIP`: Process every Nth frame for performance (default: 2)
- `SCALE_FACTOR`: Downscale frames for faster processing (default: 0.5)

## Troubleshooting

### Camera Not Opening

- Check camera permissions in System Preferences
- Try changing `CAMERA_INDEX` in `config.py` (try 0, 1, or 2)
- Ensure no other application is using the camera

### Poor Recognition Accuracy

- Register faces in good lighting conditions
- Ensure face is clearly visible and centered
- Try adjusting `RECOGNITION_THRESHOLD` in `config.py`
- Register multiple angles/expressions for better accuracy

### Performance Issues

- Increase `FRAME_SKIP` value (process fewer frames)
- Decrease `SCALE_FACTOR` (smaller frames = faster processing)
- Close other applications using CPU/GPU

### dlib Installation Issues

If you encounter issues installing dlib:

```bash
# On macOS with Homebrew
brew install cmake
pip install dlib
```

## Database

The SQLite database (`data/faces.db`) stores:
- Face ID (auto-increment)
- Person's name
- 128-dimensional face encoding (serialized)
- Timestamp of registration

You can manually inspect the database using SQLite tools:

```bash
sqlite3 data/faces.db
SELECT id, name, created_at FROM faces;
```

## Performance Tips

- The system processes every Nth frame (configurable) for better performance
- Frames are downscaled before processing to speed up detection
- Known encodings are cached in memory for fast comparison

## Future Enhancements

- Multiple photos per person for better accuracy
- Face tracking across frames
- CSV export of recognition events
- GUI with Tkinter
- Face clustering for unknown faces
- Confidence score visualization

## License

This project is provided as-is for educational and development purposes.

