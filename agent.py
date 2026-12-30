from langchain.agents import create_agent 
from langchain_google_genai import ChatGoogleGenerativeAI 
from langgraph.checkpoint.memory import InMemorySaver 

from job_tools import find_jobs 


from config import MODEL_NAME 

SYSTEM_PROMPT = """

You are an intelligent Job Finder AI Assistant.

You have access to two tools:

1. search_resume:
   Retrieve the user's technical skills, experience,
   projects, achievements and qualifications.

2. find_jobs:
   Search available job listings based on job title,
   location and remote working preferences.

Instructions:

- If the user asks for jobs based on their resume,
  retrieve relevant resume information first.

- Identify suitable job roles based on the user's
  actual skills and professional experience.

- Use the find_jobs tool to search for those roles.

- Respect the user's location and remote preferences.

- Explain why each recommended job is relevant
  to the user's resume.

- Do not invent skills, experience or job listings.

- If no matching jobs are found, clearly mention it.

Output formatting:

- Use Markdown formatting.
- Start with a heading called "Job Search Results"
  when presenting job listings.
- Display each job separately.
- Include job title, company, location, remote status,
  reason for recommendation and application link.
- Display application links as clickable "Apply Now" links.
- Separate each job using a horizontal line.
"""

# Reusable agent 

def build_agent(resume_tool = None, memory = None):
    model = ChatGoogleGenerativeAI(
        model = MODEL_NAME
        # temperature = 0
    )

    tools = [find_jobs]

    system_prompt = SYSTEM_PROMPT

    if resume_tool is not None:
        tools.append(resume_tool)

        system_prompt += """
        The user has uploaded a resume.
        Use search_resume when resume-based
        information is required.
        """

    else:

        system_prompt += """
        The user has not uploaded a resume.
        The search_resume tool is unavailable.
        Do not attempt to call it.

        For normal job searches, use find_jobs.
        If the user requests resume-based recommendations,
        ask them to upload their resume.
        """
    
    if memory is None:
        memory = InMemorySaver()
   
    modern_agent = create_agent(
        model= model,
        tools = tools,
        system_prompt= system_prompt,
        checkpointer=memory
    )

    return modern_agent

# Response Function 

def get_agent_response(agent, query, thread_id):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    final_result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": query
                }
            ]
        },
        config = config
    )
    from langchain_core.messages import ToolMessage

    # for message in final_result["messages"]:

    #     if isinstance(message, ToolMessage):

    #         print("\nTool Name:", message.name)
    #         print("Tool Response:", message.content)

    return final_result["messages"][-1].text

if __name__ == "__main__":

    agent = build_agent()

    response = get_agent_response(
        agent=agent,
        query="Find AI Jobs",
        thread_id="test_04"
    )

    print(response)