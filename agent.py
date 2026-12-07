import os
import sys
from pathlib import Path
import datetime

from dotenv import load_dotenv
from google.adk.agents import Agent, LoopAgent
from google.adk.tools import agent_tool

#env_config
load_dotenv()

MODEL = os.getenv("MODEL", "gemini-flash-latest")

#Sub-Agent: Planner
blog_planner = Agent(
    name="BlogPlanner",
    model=MODEL,
    description="Creates a practical, skimmable outlinein MArkdown.",
    instruction="""You are technical content strategist. Produce a clear markdown outline with:
    - Title 
    - Short Intro
    - 4-6 main sections (each with 2-3 bullets)
    - Conclusion
    
    if 'codebase-context' exists in state, weave in specific sections/snippets.
     Return only the outline in Markdown. 
     """,
       output_key= "blog_outline",       
)

class OutlineValidationChecker(Agent):
    def __init__(self):
        super().__init__(
            name="OutlineValidationChecker", 
            model=MODEL,
        description="Validates that the outline is usable.",
        instruction="""
        Check the outline in state 'blog_outline'. if it has a title, intro, 4-6 main sections with 2-3 bullets each, and a conclusion.
        Otherwise respond excatly "retry" and list missing pieces:
        """,
        output_key = "validation_result",
        )        


robust_blog_planner = LoopAgent(
    name="RobustBlogPlanner",
    description="Retires Planning if validation fails.",
    sub_agents=[blog_planner, OutlineValidationChecker()],
    max_iterations=3,
)

#Sub-Agent: Writer
blog_writer = Agent(
    name="BlogWriter",
    model=MODEL,
    description="Writes a blog post based on the outline.",
    instruction="""
    You are a technical content writer. Write a complete Markdown article from the outline in 'blog_outline'.

    Guidelines:
    - Audience: software engineers; skip basics and focus on practical insights.
    - Explain both the 'how' and 'why'
    - Include concise code snippets where relevant.
    - Follow the outline structure, (H2/H3).
    - Output only the final article in Markdown (no fence around the post).
    """,
)

class BlogPostValidationChecker(Agent):
    def __init__(self):
        super().__init__(
            name="BlogPostValidationChecker",
            model=MODEL,
            description="Validate the final post.",
            instruction="""
        Check  'blog_post' for: intro clear sections matching the outline, conclusion and technical points
        If passes, respond "ok". Else respond "retry" with specific fixes.
        """,
            output_key = "validation_result",
        )
robust_blog_writer = LoopAgent(
   name="RobustBlogWriter",
   description="Retries writing if validation fails.",
   sub_agents=[blog_writer, BlogPostValidationChecker()],
   max_iterations=3,
)

# Expose planner/writer as tools so the root agent can call them explicitly
planner_tool = agent_tool.AgentTool(agent=robust_blog_planner)
writer_tool  = agent_tool.AgentTool(agent=robust_blog_writer)

# Root Agent: Plan → Write 
root_agent = Agent(
   name="Blogger",
   model=MODEL,
   description="Minimal multi-agent blogger that plans and writes.",
   instruction="""
If the user gives a topic:
1) Call the planner tool to generate the outline.
2) Call the writer tool to produce the full draft.
3) End with 3 alternate titles and 2 tweet-length hooks.

Date: {datetime.datetime.now().strftime("%Y-%m-%d")}
""",
   tools=[
       planner_tool, # calls RobustBlogPlanner
       writer_tool,  # calls RobustBlogWriter
   ],
)

    
