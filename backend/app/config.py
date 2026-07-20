from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"
    database_url: str = "sqlite:///./jobagent.db"
    local_database_url: str = "sqlite:///./jobagent.db"
    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    access_token_minutes: int = 60
    app_env: str = "development"
    frontend_url: str = "http://localhost:5173"
    redis_url: str = "redis://localhost:6379/0"
    fit_score_threshold: int = 72
    max_daily_shortlist: int = 15
    local_single_user_mode: bool = True
    local_user_email: str = "admin@sologidi.local"
    local_user_password: str = "ChangeMe123!"
    greenhouse_board_tokens: str = (
        "coinbase,affirm,plaid,datadog,cloudflare,figma,reddit"
    )
    greenhouse_request_timeout: int = 20

    model_config = SettingsConfigDict(
        env_file="../.env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
