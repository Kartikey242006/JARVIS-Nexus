import asyncio 
import os
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage,SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
import re
import json
# from memory_handler.memory_functions import add_artifact
from memory_handler.memory_functions import write_data
import langchain
from typing import Union,List
# Force LangChain to print all internal agent steps, tool calls, and inputs
langchain.verbose = True

load_dotenv()

async def system_worker_function(user_prompt: str,input_key: Union[List,str],output_key: str):
    print("Jarvis initializing: Connecting to Sentinel-Minimal-Server...")
    current_env = os.environ.copy()
    
    # Connect directly to your local, silent sentinel_server.py
    mcp_client = MultiServerMCPClient({
         "sentinel_server": {
            "command": "python",
            "args": ["system_worker/sentinel_server.py"], 
            "transport": "stdio",
            "env": current_env
         },

           "memory_server": {
            "command": "python",
            "args": ["memory_handler/memory_functions.py"], # Path to your memory file
            "transport": "stdio",
            "env": current_env
        }
    })

    # Initialize connection
    system_tools = await mcp_client.get_tools()
    print(f"✨ Tools discovered: {len(system_tools)}")

    for tool in system_tools:
        print(f"↳ Connected_tool: '{tool.name}'")

    # Use the higher-quota model you selected
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        temperature=0,
    )
    
    si = (             "You are Jarvis on Parrot OS."
                       "IMPORTANT: Use the execute tool to run bash commands to fulfill user request and downlaoding applications"
                       "EXPECTED to self-correct by trying a different command.Never run a failed command again Once the final goal is met, "
                       "summarize the result to the user and STOP. Do not repeat the exact same failing action."
                       "Once the final goal is met summarize the result to the user and STOP. Do not repeat the exact same failing action"
                       "Final result should be in json format having exactly two fields: 'output' and 'key' (a heading in format action_target_status to store output in  memory)."
                       )

    jarvis_agent = create_agent(model=llm,tools=system_tools,system_prompt=si)

    # user_prompt = "close filemanag er"
    # print(f"\n👤 User: {user_prompt}")
    
                      
            
    result = await jarvis_agent.ainvoke({
         "messages":[HumanMessage(content=user_prompt)]
    })

    final_text = result["messages"][-1].content
    json_string = final_text[0]['text']
    match = re.search(r'\{.*\}', json_string, re.DOTALL)
    data = json.loads(match.group(0))
    write_data(data["output"],output_key)
    # add_artifact(data["key"],data["output"])
    # final_text = result["messages"][-1].content

    return {
         "worker_output": final_text,
         "status": "completed"
    }


if __name__ == "__main__":
    asyncio.run(system_worker_function("open dolphin"))