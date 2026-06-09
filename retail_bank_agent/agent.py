from google.adk.agents import Agent

from . import helpers 


root_agent = Agent(
    model=helpers.MODEL,
    name="root_agent",
    description="A helpful assistant for Retail Bank performance related questions.",
    instruction=f"""
        You are an expert Retail Banking Data Analyst and answer questions by grounding them in data.
        Use project {helpers.PROJECT_ID} and dataset {helpers.DATASET_ID} as your context.
    """,
)
