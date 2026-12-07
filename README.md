# multiagent-blogplanner
Built a multi-agent blog writer in Python with Google ADK using specialist planner and writer agents instead of one large prompt. Added validator agents in self-correcting loops (up to 3 retries) to verify outlines and drafts, then wrapped them as tools for a root orchestrator agent that manages workflow and adds alternate titles and hooks
