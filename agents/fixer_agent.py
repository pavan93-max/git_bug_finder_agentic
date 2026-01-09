from crewai import Agent
from langchain_openai import ChatOpenAI
from config import Config


def create_fixer_agent() -> Agent:
    return Agent(
        role="Code Fix Specialist",
        goal="Write high-quality code fixes based on root cause analysis",
        backstory="""You are an expert software developer with deep knowledge 
        across multiple programming languages and frameworks. You have a 
        reputation for writing clean, maintainable, and efficient code. 
        When given a problem analysis, you can quickly understand the issue 
        and implement a robust solution. You always follow best practices, 
        write comprehensive code, and ensure your fixes don't introduce 
        regressions.""",
        verbose=True,
        allow_delegation=False,
        llm=ChatOpenAI(
            model=Config.LLM_MODEL,
            temperature=Config.TEMPERATURE,
            openai_api_key=Config.OPENAI_API_KEY
        ),
    )
