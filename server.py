from fastmcp import FastMCP

# Initialize the server
mcp = FastMCP("My First MCP Server")

# --- 1. Define a Tool ---
# Tools are functions the AI can "call" to perform actions or calculations.
# The docstring is crucial—it tells the AI *when* and *how* to use this tool.

@mcp.tool()
def calculate_bmi(weight_kg: float, height_m: float) -> str:
    """
    Calculate Body Mass Index (BMI) given weight in kg and height in meters.
    Returns the BMI value and a health category.
    """
    bmi = weight_kg / (height_m ** 2)
    if bmi < 18.5:
        category = "Underweight"
    elif bmi < 25:
        category = "Normal weight"
    elif bmi < 30:
        category = "Overweight"
    else:
        category = "Obese"
    
    return f"BMI: {bmi:.2f} ({category})"

# --- 2. Define a Resource ---
# Resources are data sources (like files, logs, or system stats) the AI can read.
# Unlike tools, these aren't "actions" but rather "context" the AI can browse.

@mcp.resource("system://support-email")
def get_support_email() -> str:
    """Returns the support email for the organization."""
    return "help@my-mcp-server.com"

if __name__ == "__main__":
    # This runs the server over standard input/output (stdio), 
    # which is the standard way MCP clients (like Claude Desktop) connect.
    mcp.run()