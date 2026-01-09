import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()


class Config:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4")
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))
    GITHUB_TOKEN: str = os.getenv("GITHUB_TOKEN", "")
    GITHUB_REPO_OWNER: str = os.getenv("GITHUB_REPO_OWNER", "")
    GITHUB_REPO_NAME: str = os.getenv("GITHUB_REPO_NAME", "")
    MONITOR_INTERVAL: int = int(os.getenv("MONITOR_INTERVAL", "60"))
    ENABLE_AUTO_FIX: bool = os.getenv("ENABLE_AUTO_FIX", "true").lower() == "true"
    ENABLE_SECURITY_AUDIT: bool = os.getenv("ENABLE_SECURITY_AUDIT", "true").lower() == "true"
    ENABLE_AUTO_PR: bool = os.getenv("ENABLE_AUTO_PR", "true").lower() == "true"
    
    @classmethod
    def validate(cls) -> bool:
        required = [
            cls.OPENAI_API_KEY,
            cls.GITHUB_TOKEN,
            cls.GITHUB_REPO_OWNER,
            cls.GITHUB_REPO_NAME,
        ]
        return all(required)
    
    @classmethod
    def get_repo_full_name(cls) -> str:
        return f"{cls.GITHUB_REPO_OWNER}/{cls.GITHUB_REPO_NAME}"

