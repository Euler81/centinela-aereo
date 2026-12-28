import os

from dotenv import load_dotenv

load_dotenv()

# Configuración básica
VIDEO_SOURCE = os.getenv("VIDEO_SOURCE", "data/sample/demo.mp4")
MIN_TRACK_FRAMES = int(os.getenv("MIN_TRACK_FRAMES", "5"))
DB_PATH = os.getenv("DB_PATH", "data/storage.db")

