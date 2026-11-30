from mcp.server.mcpserver import MCPServer
from src.job_api import fetch_linkedin_jobs, fetch_naukri_jobs 

mcp = MCPServer("Job Recommender")

@mcp.tool()
async def fetchlinkedin(listofkey):
    return fetch_linkedin_jobs(listofkey)

@mcp.tool()
async def fetchnaukri(listofkey):
    return fetch_naukri_jobs(listofkey)


if __name__ == "__main__":
    mcp.run(transport='stdio')