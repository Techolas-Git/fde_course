"""All configuration comes from environment variables, never from code.
Locally they come from a .env file; on the host you set them in the dashboard."""
import os


class Settings:
    def __init__(self) -> None:
        self.database_url = os.environ["DATABASE_URL"]  # required: crash early if missing
        self.frontend_origin = os.environ.get("FRONTEND_ORIGIN", "http://localhost:5173")
        self.environment = os.environ.get("ENVIRONMENT", "development")
        self.rate_limit_per_minute = int(os.environ.get("RATE_LIMIT_PER_MINUTE", "20"))


def load_settings() -> Settings:
    return Settings()


if __name__ == "__main__":
    s = load_settings()
    print("environment:", s.environment)
    print("frontend origin:", s.frontend_origin)
    print("database:", s.database_url.split("@")[-1])  # never print the password part
