import logging
import os

LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "output.log")

def setup_logger():
    """Setup logging for the AI assistant."""
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8",
    )
    logging.info("Logger initialized.")
