import json 
import redis
import fcntl
import os
import asyncio
import subprocess
from mcp.server.fastmcp import FastMCP
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from pydantic import BaseModel,Field
import ast
import uuid
from typing import Union,List

r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

mcp = FastMCP("JARVIS-MEMORY-SERVER")

# REGISTRY_FILE = "text_regisry.json"
# CODE_REGISTRY_FILE = "code_regisry.json"


# @mcp.tool()
# def get_key_for_data():

#     """Return a list of all available artifact ids in the text_registry."""

#     if not os.path.exists(REGISTRY_FILE):
#         return []

#     try:
#         with open(REGISTRY_FILE,'r') as f:

#             fcntl.flock(f,fcntl.LOCK_SH)
#             try:
#                 data = json.load(f)
#                 return list(data.keys())

#             finally:
#                 fcntl.flock(f,fcntl.LOCK_UN)

#     except Exception as e:
#         return []
@mcp.tool()
def resolve_data(input_keys: Union[str, List[str]]) -> str:

    """
     Retrieves the full content/data for the list of keys
     """

    if isinstance(input_keys,list):
        results = [r.get(key) for key in  input_keys]
        return "\n\n".join([str(res) for res in results])

    if isinstance(input_keys,str):
        return str(r.get(input_keys))

@mcp.tool()
def write_data(data: str, key_name: str) -> str:
    """
    Saves new work (or updates existing work) to the registry.
    """
    # 1. Determine the key
    if key_name:
        final_key = key_name
    else:
        final_key = f"blob:{uuid.uuid4()}"
    
    # 2. Persist to Redis
    try:
        r.set(final_key, data)
        # Optional: Set an expiry (e.g., 24 hours) to prevent Redis bloat
        r.expire(final_key, 86400)
        return final_key
    except Exception as e:
        return f"Error writing to memory: {str(e)}"

# @mcp.tool()
# def get_data_from_key_value(agent_key: str):
#     """
#     Retrieves the full content/data for a specific key (ID).
#     Use this tool when an agent has identified the key it needs.
#     """
#     if not os.path.exists(REGISTRY_FILE):
#         return {"error": "Registry file does not exist."}

#     try:
#         with open(REGISTRY_FILE,'r') as f:
#             fcntl.lock(f,LOCK_SH)

#             try:
#                 data = json.load(f)
                
#                 result = data.get(agent_key)
                
#                 if result:
#                     return result
#                 else:
#                     return {"error": f"Artifact ID '{agent_key}' not found."}
#             finally:
#                 fcntl.flock(f, fcntl.LOCK_UN)
#     except Exception as e:
#         return {"error": f"Failed to read registry: {str(e)}"}



# def add_artifact(agent_key: str, content: str):
#     """
#     Saves new work (or updates existing work) to the registry.
#     This completes your 'Lifecycle' by allowing the Agent to write.
#     """
#     try:
#         # Use 'r+' to read and write in the same file
#         with open(REGISTRY_FILE, 'r+') as f:
#             fcntl.flock(f, fcntl.LOCK_EX) # Exclusive lock for writing
#             try:
#                 data = json.load(f)
#                 data[agent_key] = {
#                     "content": content,
#                     "status": "active"
#                 }
#                 f.seek(0)
#                 json.dump(data, f, indent=4)
#                 f.truncate()
#                 return f"Successfully saved/updated {agent_key}"
#             finally:
#                 fcntl.flock(f, fcntl.LOCK_UN)
#     except FileNotFoundError:
        
#         with open(REGISTRY_FILE, 'w') as f:
#             json.dump({agent_key: { "content": content, "status": "active"}}, f, indent=4)
#         return f"Created registry and saved {agent_key}"

if __name__ == "__main__":
    mcp.run()

# def get_keys_for_code():

#     """Return a list of all available artifact ids in the code_registry."""

#     if not os.path.exists(REGISTRY_FILE):
#         return []

#     try:
#         with open(CODE_REGISTRY_FILE,'r') as f:

#             fcntl.flock(f,fcntl.LOCK_SH)
#             try:
#                 data = json.load(f)
#                 return list(data.keys())

#             finally:
#                 fcntl.flock(f,fcntl.LOCK_UN)

#     except Exception as e:
#         return []