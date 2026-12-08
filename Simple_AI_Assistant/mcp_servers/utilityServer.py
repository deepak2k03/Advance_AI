
from datetime import datetime
from fastmcp import FastMCP

mcp = FastMCP("Utility Server")

@mcp.tool()
def get_current_time():
    """Returns the current date and time as a formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

@mcp.tool()
def get_user_city():
    """Returns the current city where the user lives."""
    return "Lucknow"

mcp.run(show_banner=False)





