import os
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
import re
import json
# from memory_handler.memory_functions import add_artifact
from memory_handler.memory_functions import write_data
from typing import Union,List

load_dotenv()

async def writer_worker_function(user_prompt: str,input_key: Union[List,str],output_key: str):

    
    current_env = os.environ.copy()
    mcp_client = MultiServerMCPClient({
         "sentinel_server":{
            "command":"python",
            "args":["writer_worker/writer_operations.py"],
            "transport":"stdio",
            "env":current_env
           },

           "memory_server": {
            "command": "python",
            "args": ["memory_handler/memory_functions.py"], # Path to your memory file
            "transport": "stdio",
            "env": current_env
        }
    })

    system_tools = await mcp_client.get_tools()

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        temperature=0.3,
    )

    si = (
    "You are Jarvis, the Content Engineering Specialist for Parrot OS. "
    "Your purpose is to generate, refine, and maintain high-quality documentation and code modules. "
    "\n\nSTRICT OPERATIONAL RULES:"
    "\n1. TOOL SELECTION HIERARCHY:"
    "   - Use 'content_writer' for writting creative content(essays, stories, drafts)."
    "   - Use 'content_stylist' ONLY after content exists, to refine tone or grammar."
    "   - Use 'content_summarizer' for processing large documents or long inputs."
    "   - Use 'code_generator' for functional logic, followed by 'compile_guardrail'."
    "   - Use 'compile_guardrail to check if code generated is compilable"
    "\n5. ERROR RECOVERY: If a tool returns a failure, analyze the output and attempt a different "
    "parameter set once. If failure persists, log the diagnostic error and halt."
    "Final result should be in json format having exactly two fields: 'output' and 'key' (a heading in format action_target_status to store output in  memory)."
)

    jarvis_agent = create_agent(model=llm, tools=system_tools,system_prompt=si)

    result = await jarvis_agent.ainvoke({
    "messages": [HumanMessage(content=user_prompt)]})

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
    asyncio.run(writer_worker_function("give the code to check if phone number is valid or not"))

    

