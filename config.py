"""
Configuration settings for the facial recognition system.
"""

# Recognition settings
RECOGNITION_THRESHOLD = 0.6
MIN_DETECTION_CONFIDENCE = 0.5

# Camera settings
CAMERA_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# Database
DB_PATH = "data/faces.db"

# Photo storage
PHOTOS_DIR = "data/photos"  # Directory to save recognition photos
BATCH_REGISTRATION_COUNT = 5  # Number of frames to capture for batch registration

# Colors (BGR format for OpenCV)
BOX_COLOR_KNOWN = (0, 255, 0)    # Green
BOX_COLOR_UNKNOWN = (0, 0, 255)  # Red
TEXT_COLOR = (255, 255, 255)     # White
TEXT_BG_COLOR = (0, 0, 0)        # Black

# Performance settings
FRAME_SKIP = 2  # Process every Nth frame for recognition
SCALE_FACTOR = 0.5  # Downscale frames for faster processing

