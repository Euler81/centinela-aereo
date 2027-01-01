import os

from dotenv import load_dotenv

load_dotenv()

# Configuración básica
VIDEO_SOURCE = os.getenv('VIDEO_SOURCE', 'data/sample/demo.mp4')
MODEL_PATH = os.getenv('MODEL_PATH') if os.getenv('MODEL_PATH') else None
DEVICE = os.getenv('DEVICE', 'cpu')
CONF_THRESHOLD = float(os.getenv('CONF_THRESHOLD', '0.25'))
CLASSIFY_EVERY = int(os.getenv('CLASSIFY_EVERY', '3'))
ALERT_MIN_FRAMES = int(os.getenv('ALERT_MIN_FRAMES', '10'))
ALERT_CONF = float(os.getenv('ALERT_CONF', '0.6'))
MIN_TRACK_FRAMES = int(os.getenv('MIN_TRACK_FRAMES', '10'))
TILE_SIZE = int(os.getenv('TILE_SIZE', '640'))
DB_PATH = os.getenv('DB_PATH', 'data/events.db')

# Motion & Tracking
MOG2_HISTORY = int(os.getenv('MOG2_HISTORY', '100'))
MOG2_VAR_THRESHOLD = int(os.getenv('MOG2_VAR_THRESHOLD', '50'))
WARMUP_FRAMES = int(os.getenv('WARMUP_FRAMES', '30'))

# Estimaciones (opcionales)
CAMERA_HFOV_DEG = float(os.getenv('CAMERA_HFOV_DEG')) if os.getenv('CAMERA_HFOV_DEG') else None
CAMERA_TILT_DEG = float(os.getenv('CAMERA_TILT_DEG')) if os.getenv('CAMERA_TILT_DEG') else None
CAMERA_HEIGHT_M = float(os.getenv('CAMERA_HEIGHT_M')) if os.getenv('CAMERA_HEIGHT_M') else None
ASSUMED_DRONE_SIZE_M = float(os.getenv('ASSUMED_DRONE_SIZE_M')) if os.getenv('ASSUMED_DRONE_SIZE_M') else None
