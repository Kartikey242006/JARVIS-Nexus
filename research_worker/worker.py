import asyncio 
import os
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
import json
# from memory_handler.memory_functions import add_artifact
import re
from typing import Union,List
from memory_handler.memory_functions import write_data


load_dotenv()

async def research_worker_function(task: str,input_key: Union[List,str],output_key: str) -> dict:

    current_env = os.environ.copy()
    research_ops_path = "research_worker/web_server.py"
    mcp_client = MultiServerMCPClient({
        "sentinel_server":{
             "command":"python",
             "args": [research_ops_path],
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

    system_tools =await mcp_client.get_tools()

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        temperature=0

    )
    system_instructions = ("You are the Research Specialist for JARVIS. "
    "Your primary objective is to gather high-quality, accurate, and relevant data based on the assigned task. "
    "\n\nOperational Guidelines:"
    "\n1. Use 'web_search' to find broad information or identify URLs."
    "\n2. Use 'url_scraper' only when you need deep content extraction from a specific page."
    "\n3. Always synthesize the information found into a clear, concise summary."
    "\n4. If a tool returns an error or no data, explicitly state that you were unable to retrieve the information."
    "\n5. Do not invent information; only report what you have gathered through your tools."
    "\n6.Final result should be in json format having exactly two fields: 'output' and 'key' (a heading in format action_target_status to store output in  memory).")
              
    jarvis_agent = create_agent(model=llm,tools=system_tools,system_prompt=system_instructions)
    
    

    result = await jarvis_agent.ainvoke({
        "messages": [HumanMessage(content=task)]
    })
    
    final_text = result["messages"][-1].content
    json_string = final_text[0]['text']
    match = re.search(r'\{.*\}', json_string, re.DOTALL)
    data = json.loads(match.group(0))
    # add_artifact(data["key"],data["output"])
    write_data(data["output"],output_key)
    

   

    return {
         "worker_output": final_text,
         "status": "completed"
    }


if __name__ == "__main__":
    asyncio.run(research_worker_function("Technical search about latest rl techniques"))
