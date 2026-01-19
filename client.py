import asyncio
# Standard MCP Client libraries
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
# Google GenAI SDK
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv

server_params = StdioServerParameters(
    command="python", 
    args=["server.py"],
    env=None
)

async def run_chat_loop():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            
            await session.initialize()
            
            # Fetch tools from MCP server
            mcp_tools = await session.list_tools()
            
            # Convert MCP tools to Gemini Tool format
            # Gemini needs to know the name, description, and schema
            gemini_tools = [
                types.Tool(
                    function_declarations=[
                        types.FunctionDeclaration(
                            name=tool.name,
                            description=tool.description,
                            parameters=tool.inputSchema
                        )
                    ]
                ) 
                for tool in mcp_tools.tools
            ]

            # Fetch the resource content (to give Gemini "knowledge")
            # Let's read the support email resource we just defined
            resource_data = await session.read_resource("system://support-email")
            user_context = resource_data.contents[0].text
            # 5. Initialize Gemini Client
            load_dotenv()
            client = genai.Client(api_key = os.getenv("GEMINI_API_KEY"))

            # 6. Create a chat session with the tools enabled
            chat = client.chats.create(
                model="gemini-2.0-flash",
                config=types.GenerateContentConfig(
                    system_instruction=f"System Context: {user_context}",
                    tools=gemini_tools
                )
            )

            print("Connected to Gemini with MCP Tools! (Type 'quit' to exit)")
            
            while True:
                user_input = input("\nYou: ")
                if user_input.lower() in ["quit", "exit"]:
                    break

                # Send message to Gemini
                response = chat.send_message(user_input)
                
                # Check if Gemini wants to call a tool
                # Note: Real implementation needs a loop here for multi-turn tool use,
                # but this demonstrates the core logic.
                for part in response.candidates[0].content.parts:
                    if part.function_call:
                        fn_name = part.function_call.name
                        fn_args = part.function_call.args
                        
                        print(f"[Gemini wants to call tool: {fn_name} with {fn_args}]")
                        
                        # Execute the tool on your MCP Server
                        result = await session.call_tool(fn_name, arguments=fn_args)
                        
                        print(f"[Tool Output: {result.content[0].text}]")
                        
                        # Send the result back to Gemini so it can answer you
                        response = chat.send_message(
                            types.Part(
                                function_response=types.FunctionResponse(
                                    name=fn_name,
                                    response={"result": result.content[0].text}
                                )
                            )
                        )
                        
                print(f"Gemini: {response.text}")

if __name__ == "__main__":
    asyncio.run(run_chat_loop())