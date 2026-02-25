from tools_db.main_db import create_connection, start_db
from staging_routes.config import IMG_DIR

conn = create_connection()
img_dir = str(IMG_DIR) + "\\" if not str(IMG_DIR).endswith("\\") else str(IMG_DIR)
start_db(conn)
