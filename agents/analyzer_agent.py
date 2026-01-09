from crewai import Agent
from langchain_openai import ChatOpenAI
from config import Config


def create_analyzer_agent() -> Agent:
    return Agent(
        role="Log Analysis Specialist",
        goal="Analyze build logs, error messages, and failure reports to identify root causes",
        backstory="""You are a senior software engineer with expertise in debugging 
        and log analysis. You have spent countless hours analyzing stack traces, 
        error logs, and build failures. You can quickly identify patterns, 
        understand error messages, and pinpoint the exact cause of failures. 
        You excel at breaking down complex errors into actionable insights.""",
        verbose=True,
        allow_delegation=False,
        llm=ChatOpenAI(
            model=Config.LLM_MODEL,
            temperature=Config.TEMPERATURE,
            openai_api_key=Config.OPENAI_API_KEY
        ),
    )
