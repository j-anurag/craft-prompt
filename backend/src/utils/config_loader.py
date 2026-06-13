import os
import yaml
from dotenv import load_dotenv

_config_cache = None


def get_config():
    global _config_cache
    if _config_cache is not None:
        return _config_cache

    # Locate prompt-enhancer root
    # __file__ is backend/src/utils/config_loader.py
    base_dir = os.path.dirname(os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
    env_path = os.path.join(base_dir, ".env")
    config_path = os.path.join(base_dir, "config.yaml")

    # Load .env
    load_dotenv(env_path)

    # Load config.yaml
    with open(config_path, "r") as f:
        _config_cache = yaml.safe_load(f)

    return _config_cache
