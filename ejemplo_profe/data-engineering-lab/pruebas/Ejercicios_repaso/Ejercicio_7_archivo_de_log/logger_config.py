from pathlib import Path
import logging

BASE_DIR = Path(__file__).resolve().parent.parent

lOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = lOG_DIR / "pipeline.log"

def configure_logging():
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    formatter = logging.Formatter("%(asctime)s - %(levelname)s-  %(name)s - %(message)s ")
    console_handler = logging.StreamHandler()


print(BASE_FILE)