from mcp.server.fastmcp import FastMCP
import asyncio
import re
import fcntl
import json
import os
import signal
import tempfile

# Minimalist server initialization - Quiet on stdio channels!
mcp = FastMCP("Sentinel-Minimal-Server")
REGISTRY_FILE = "text_regisry.json"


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

# @mcp.tool()
# async def execute(command: str) -> str:

    
#     """Executes arbitrary shell commands on parrot os,perform basic system functions like volume,brightness downloding applications in parrot os via /bin/bash and returns clean, verified outputs or errors."""
#     if not command.strip():
#         return "Failiure empty command string provided"

#     new_com = f"{command} && echo ' [ENGINE SUCCESSFULL] ' || echo '[ENGINE FAILIURE]'" 

#     try:
#         process= await asyncio.create_subprocess_shell(
#             new_com,
#             stdout=asyncio.subprocess.PIPE,
#             stderr=asyncio.subprocess.PIPE,
#             start_new_session=True,
#             cwd="/home/kartikey/jarvis_v2_local_memory"
#         )

#         stdout_bytes, stderr_bytes = await asyncio.wait_for(process.communicate(), timeout=100.0)
        
#         stdout = stdout_bytes.decode('utf-8', errors='replace').strip()
#         stderr = stderr_bytes.decode('utf-8', errors='replace').strip()
#         combined = f"{stdout}\n{stderr}".strip()

#         new_combine = combined.replace("[ENGINE SUCCESSFULL]","").replace("[ENGINE FAILIURE]","").strip()

#         if "[ENGINE SUCCESSFULL]" in combined:
#             if len(new_combine) < 400:
#                 return new_combine
#             return new_combine[-400:]

#         else:
#             return "Failed to execute the command"

#     except asyncio.TimeoutExpired:
#         return "FAILURE: Command timed out after 100 seconds."
#     except Exception as e:
#         return f"CRITICAL_EXCEPTION: {str(e)}"
            

@mcp.tool()
async def execute(command: str) -> str:
    """xecutes arbitrary shell commands on parrot os,perform basic system functions like volume,brightness downloding applications in parrot os via /bin/bash and returns clean, verified outputs or errors."""
    if not command.strip():
        return "Failure: empty command string provided"

    # Use a temp file instead of PIPE to prevent buffer deadlocks
    with tempfile.NamedTemporaryFile(mode='w+', delete=True) as tmp:
        # We redirect output to the temp file
        new_com = f"{command} > {tmp.name} 2>&1"

        try:
            # 1. Added start_new_session=True to allow process group killing
            # 2. Redirected stdout/stderr to None (letting shell redirection handle it)
            process = await asyncio.create_subprocess_shell(
                new_com,
                stdout=None,
                stderr=None,
                start_new_session=True,
                cwd="/home/kartikey/jarvis_v2_local_memory"
            )

            # Wait for completion
            await asyncio.wait_for(process.wait(), timeout=100.0)
            
            # Read the result from the file
            tmp.seek(0)
            output = tmp.read().strip()
            
            return output[-400:] if len(output) > 400 else (output or "Success")

        except asyncio.TimeoutExpired:
            # 3. CRITICAL: Kill the entire process group, not just the parent
            os.killpg(os.getpgid(process.pid), signal.SIGTERM)
            return "FAILURE: Command timed out after 100 seconds and was terminated."
        except Exception as e:
            return f"CRITICAL_EXCEPTION: {str(e)}"

# @mcp.tool()
# async def sys_fun(cli_command: str) -> str:
#     """
#     Executes shell commands to control system hardware. 
#     Use this for:
#     1. Adjusting Display Brightness (e.g., 'brightnessctl set 50%')
#     2. Adjusting Audio Volume (e.g., 'amixer set Master 50%')
#     3. Controlling system power states or settings.
#     Provide the exact CLI command to be executed.
#     """
#     try:
#         # This executes the command directly in the shell
#         result = subprocess.run(
#             cli_command, 
#             shell=True, 
#             capture_output=True, 
#             text=True
#         )
        
#         if result.returncode == 0:
#             return f"SUCCESS: {result.stdout.strip()}"
#         else:
#             return f"ERROR: {result.stderr.strip()}"
            
#     except Exception as e:
#         return f"CRITICAL FAILURE: {str(e)}"
    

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

# async def main():
#     # You can change this command to test different scenarios
#     result = await execute("ls -la && pwd")
#     print(f"--- TEST RESULT ---\n{result}")

if __name__ == "__main__":
    mcp.run(transport="stdio")