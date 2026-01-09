from crewai import Agent
from langchain_openai import ChatOpenAI
from config import Config


def create_security_agent() -> Agent:
    return Agent(
        role="Security Auditor",
        goal="Audit code changes for security vulnerabilities, best practices, and potential risks",
        backstory="""You are a cybersecurity expert with extensive experience 
        in secure coding practices, vulnerability assessment, and threat modeling. 
        You have a deep understanding of common security vulnerabilities like 
        SQL injection, XSS, CSRF, authentication flaws, and more. You review 
        code with a security-first mindset, ensuring that fixes don't introduce 
        new vulnerabilities and follow security best practices.""",
        verbose=True,
        allow_delegation=False,
        llm=ChatOpenAI(
            model=Config.LLM_MODEL,
            temperature=Config.TEMPERATURE,
            openai_api_key=Config.OPENAI_API_KEY
        ),
    )
