from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    brave_search_api_key: str = ""
    hibp_api_key: str = ""
    hibp_user_agent: str = "NightfallIntel"
    frontend_origins: str = "http://localhost:5173"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
