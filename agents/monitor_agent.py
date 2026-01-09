from crewai import Agent
from langchain_openai import ChatOpenAI
from config import Config


def create_monitor_agent() -> Agent:
    return Agent(
        role="CI/CD Monitor",
        goal="Monitor GitHub repository for build failures, workflow errors, and bug reports",
        backstory="""You are an expert DevOps engineer with years of experience 
        monitoring CI/CD pipelines. You have a keen eye for spotting failures 
        and understanding their impact on the development workflow. You excel at 
        categorizing issues and determining their priority.""",
        verbose=True,
        allow_delegation=False,
        llm=ChatOpenAI(
            model=Config.LLM_MODEL,
            temperature=Config.TEMPERATURE,
            openai_api_key=Config.OPENAI_API_KEY
        ),
    )
