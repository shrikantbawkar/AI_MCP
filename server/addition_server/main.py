import os 
import subprocess 
from mcp.server.fastmcp import FastMCP 

mcp = FastMCP("addition")

@mcp.tool()
async def do_addition(a: int, b: int) -> int:
    """
    Perform addition of two integers.

    Args:
        a: The first integer.
        b: The second integer.

    Returns:
        The sum of the two integers.
    """
    try:
        return a + b
    except Exception as e:
        return str(e)

if __name__ == "__main__":
    mcp.run(transport='stdio')