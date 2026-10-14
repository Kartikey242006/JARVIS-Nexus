import asyncio 
import os
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import  create_agent
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel,Field
import json
from typing import Union,List
# from memory_handler.memory_functions import add_artifact
import re
from memory_handler.memory_functions import write_data

load_dotenv()

class Jarvis_output(BaseModel):
    output: str = Field(description = "The output after execution of the prompt")
    key: str= Field(description="A heading to store this output in a memory ")


async def file_worker_function(user_prompt: str,input_key: Union[List,str],output_key: str):
    print("Jarvis initializing: Connecting to Sentinel-Minimal-Server...")
    
    # Ensure this path is relative to where you run the script
    file_ops_path = "file_worker/file_operations.py"
    
    mcp_client = MultiServerMCPClient({
         "sentinel_server": {
            "command": "python",
            "args": [file_ops_path], 
            "transport": "stdio",
            "env": os.environ.copy()
         },

           "memory_server": {
            "command": "python",
            "args": ["memory_handler/memory_functions.py"], # Path to your memory file
            "transport": "stdio",
            "env": os.environ.copy()
        }
    })

    system_tools = await mcp_client.get_tools()
    
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite", # Use a stable model string
        temperature=0,
    )
    
    
    
    
    
    # 4. Define Instructions
    system_instructions = (
                       "You are Jarvis on Parrot OS. Use your file tools to manage local memory. "
                       "Use the open_file launch or open a file. "
                       "IMPORTANT: The 'write_file' tool only works on files that already exist; "
                       "use 'create_file' first if a file is new. If a tool returns an error, you are "
                       "EXPECTED to self-correct by trying a different tool. Once the final goal is met, "
                       "summarize the result to the user and STOP. Do not repeat the exact same failing action."
                       "Final result should be in json format having exactly two fields: 'output' and 'key' woth a heading in format action_target_status to store output in  memory."
    )

    
    jarvis_agent = create_agent(
     model=llm, 
     tools=system_tools,
     system_prompt=system_instructions
     
)
    result = await jarvis_agent.ainvoke({
    "messages": [HumanMessage(content=user_prompt)]
})
    
    final_text = result["messages"][-1].content
    json_string = final_text[0]['text']
    match = re.search(r'\{.*\}', json_string, re.DOTALL)
    data = json.loads(match.group(0))
    write_data(data["output"],output_key)
    
   
    
    return {
         "worker_output": final_text,
         "status": "completed"
    }

if __name__ == "__main__":
    asyncio.run(file_worker_function("delete a file ramu.txt"))