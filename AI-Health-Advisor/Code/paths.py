import os

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ENV_FPATH = os.path.join(ROOT_DIR, ".env")

CODE_DIR = os.path.join(ROOT_DIR, "Code")

APP_CONFIG_FPATH = os.path.join(CODE_DIR, "config", "config.yaml")
PROMPT_CONFIG_FPATH = os.path.join(CODE_DIR, "config", "prompt_config.yaml")


OUTPUTS_DIR = os.path.join(ROOT_DIR, "outputs")

# Data directories and files
DATA_DIR = os.path.join(CODE_DIR, "data")
NIGERIAN_FOOD_CSV_FPATH = os.path.join(DATA_DIR, "nigerian_food_csv.txt")
USER_PROFILES_FPATH = os.path.join(DATA_DIR, "db_users_profiles.json")
USER_PREFERENCES_FPATH = os.path.join(DATA_DIR, "db_users_preferences.json")
USER_TRACKING_FPATH = os.path.join(DATA_DIR, "db_users_tracking.json")

VECTOR_DB_DIR = os.path.join(OUTPUTS_DIR, "vector_db")

CHAT_HISTORY_DB_FPATH = os.path.join(OUTPUTS_DIR, "chat_history.db")