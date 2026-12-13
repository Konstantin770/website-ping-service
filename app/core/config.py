import os

from sqlalchemy import URL


class Settings:
    def __init__(self):
        self.database_url = URL.create(
            drivername="postgresql+psycopg",
            username=os.environ["POSTGRES_USER"],
            password=os.environ["POSTGRES_PASSWORD"],
            host=os.environ["POSTGRES_HOST"],
            port=int(os.environ["POSTGRES_PORT"]),
            database=os.environ["POSTGRES_DB"],
        )

        self.redis_host = os.environ["REDIS_HOST"]
        self.redis_port = int(os.environ["REDIS_PORT"])


settings = Settings()
