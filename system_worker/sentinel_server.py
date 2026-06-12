from mcp.server.fastmcp import FastMCP
import asyncio
import re
import fcntl
import json

# Minimalist server initialization - Quiet on stdio channels!
mcp = FastMCP("Sentinel-Minimal-Server")
REGISTRY_FILE = "text_regisry.json"


def add_artifact(agent_key: str, content: str):
    """
    Saves new work (or updates existing work) to the registry.
    This completes your 'Lifecycle' by allowing the Agent to write.
    """
    try:
        # Use 'r+' to read and write in the same file
        with open(REGISTRY_FILE, 'r+') as f:
            fcntl.flock(f, fcntl.LOCK_EX) # Exclusive lock for writing
            try:
                data = json.load(f)
                data[agent_key] = {
                    "content": content,
                    "status": "active"
                }
                f.seek(0)
                json.dump(data, f, indent=4)
                f.truncate()
                return f"Successfully saved/updated {agent_key}"
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)
    except FileNotFoundError:
        
        with open(REGISTRY_FILE, 'w') as f:
            json.dump({agent_key: { "content": content, "status": "active"}}, f, indent=4)
        return f"Created registry and saved {agent_key}"

@mcp.tool()
async def execute(command: str) -> str:

    
    """Executes arbitrary shell commands on the host system via /bin/bash and returns clean, verified outputs or errors."""
    if not command or not command.strip():
        return "FAILURE: Empty command string provided."

    # Using double quotes for internal echoes to prevent collision with agent single quotes
    wrapped_command = (
        f"{command.strip()} && echo \"[ENGINE_TAG] Success Code: 0\" "
        f"|| echo \"[ENGINE_TAG] Failed Code: $?\""
    )

    add_artifact("command24",command)

    try:
        # UPGRADE: Non-blocking async subprocess execution
        process = await asyncio.create_subprocess_exec(
            "/bin/bash", "-c", wrapped_command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd="/home/kartikey/jarvis_v2_local_memory"  # Your targeted workspace folder
        )

        try:
            # Enforce your hard 10-second timeout ceiling asynchronously
            stdout_bytes, stderr_bytes = await asyncio.wait_for(process.communicate(), timeout=10.0)
        except asyncio.TimeoutExpired:
            try:
                process.kill()
            except ProcessLookupError:
                pass
            return f"FAILURE: Command '{command}' timed out after 10 seconds."

        # Decode raw streams smoothly
        stdout = stdout_bytes.decode('utf-8', errors='replace').strip()
        stderr = stderr_bytes.decode('utf-8', errors='replace').strip()
        
        # Combine streams for absolute analytical visibility
        combined_output = f"{stdout}\n{stderr}".strip()

        # Hardened RegEx matching looking for our explicit tags
        success_match = re.search(r'\[ENGINE_TAG\] Success Code: 0', combined_output)
        failure_match = re.search(r'\[ENGINE_TAG\] Failed Code: (\d+)', combined_output)

        if success_match:
            # Strip out the engine tracking tags completely before passing data back
            clean_output = re.sub(r'\[ENGINE_TAG\].*', '', combined_output).strip()
            return clean_output or f"command {command} executed successfully"

        elif failure_match:
            exit_code = failure_match.group(1)
            # Clean the error logs for the agent's self-correction layer
            clean_error = re.sub(r'\[ENGINE_TAG\].*', '', combined_output).strip()
            return f"FAILURE: Command '{command}' failed with exit code {exit_code}. Error:\n{clean_error}"

        else:
            # Robust fallback if the shell is abruptly severed
            return f"FAILURE: Process ended prematurely. Raw output:\n{combined_output}"
            
    except Exception as e:
        return f"CRITICAL TOOL EXCEPTION: {str(e)}"

def add_artifact(agent_key: str, content: str):
    """
    Saves new work (or updates existing work) to the registry.
    This completes your 'Lifecycle' by allowing the Agent to write.
    """
    try:
        # Use 'r+' to read and write in the same file
        with open(REGISTRY_FILE, 'r+') as f:
            fcntl.flock(f, fcntl.LOCK_EX) # Exclusive lock for writing
            try:
                data = json.load(f)
                data[agent_key] = {
                    "content": content,
                    "status": "active"
                }
                f.seek(0)
                json.dump(data, f, indent=4)
                f.truncate()
                return f"Successfully saved/updated {agent_key}"
            finally:
                fcntl.flock(f, fcntl.LOCK_UN)
    except FileNotFoundError:
        
        with open(REGISTRY_FILE, 'w') as f:
            json.dump({agent_key: { "content": content, "status": "active"}}, f, indent=4)
        return f"Created registry and saved {agent_key}"

if __name__ == "__main__":
    mcp.run(transport="stdio")