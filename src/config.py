"""
Configuration settings for AI Phone Call & Chat Agent
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = True
    secret_key: str = "change-this-in-production"

    # AI Providers
    openai_api_key: Optional[str] = None
    openai_model: str = "gpt-4-turbo-preview"
    anthropic_api_key: Optional[str] = None
    anthropic_model: str = "claude-3-opus-20240229"
    ai_provider: str = "openai"

    # Twilio
    twilio_account_sid: Optional[str] = None
    twilio_auth_token: Optional[str] = None
    twilio_phone_number: Optional[str] = None

    # Business Info
    business_name: str = "Mario's Italian Restaurant"
    business_phone: str = "+1234567890"
    business_email: str = "info@restaurant.com"
    business_address: str = "123 Main Street, New York, NY 10001"

    # Business Hours
    business_hours_mon: str = "11:00-22:00"
    business_hours_tue: str = "11:00-22:00"
    business_hours_wed: str = "11:00-22:00"
    business_hours_thu: str = "11:00-22:00"
    business_hours_fri: str = "11:00-23:00"
    business_hours_sat: str = "10:00-23:00"
    business_hours_sun: str = "10:00-21:00"

    # Notifications
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    notification_email: Optional[str] = None
    sms_notification_number: Optional[str] = None

    # n8n Integration
    n8n_webhook_url: Optional[str] = None
    n8n_api_key: Optional[str] = None

    # POS Integration
    pos_webhook_url: Optional[str] = None
    pos_api_key: Optional[str] = None

    # Database
    database_url: str = "sqlite+aiosqlite:///./data/ai_agent.db"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def get_business_hours(self) -> dict:
        """Get business hours as a dictionary"""
        return {
            "Monday": self.business_hours_mon,
            "Tuesday": self.business_hours_tue,
            "Wednesday": self.business_hours_wed,
            "Thursday": self.business_hours_thu,
            "Friday": self.business_hours_fri,
            "Saturday": self.business_hours_sat,
            "Sunday": self.business_hours_sun,
        }


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    return Settings()
