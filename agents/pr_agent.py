from crewai import Agent
from langchain_openai import ChatOpenAI
from config import Config


def create_pr_agent() -> Agent:
    return Agent(
        role="Pull Request Manager",
        goal="Create well-documented Pull Requests with clear descriptions of changes and fixes",
        backstory="""You are an experienced technical writer and developer 
        relations specialist. You excel at creating clear, comprehensive 
        documentation and PR descriptions that help reviewers understand 
        the context, changes, and impact of code modifications. You ensure 
        that all PRs follow best practices with proper titles, descriptions, 
        and labels.""",
        verbose=True,
        allow_delegation=False,
        llm=ChatOpenAI(
            model=Config.LLM_MODEL,
            temperature=Config.TEMPERATURE,
            openai_api_key=Config.OPENAI_API_KEY
        ),
    )
