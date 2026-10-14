from pathlib import Path
import asyncio
import os
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
import numpy as np
import ollama
import subprocess
from hitl import human_approval


mcp = FastMCP("JARVIS-FILE-OPERATIONS")

MODEL_NAME = "nomic-embed-text:latest"
THRESHOLD = 0.9

folder_path = Path("/home/kartikey/jarvis_v2_local_memory")
folder_path.mkdir(parents=True, exist_ok=True)


@mcp.tool()
def read_file(filename: str,lines: int = 100) ->str:
    
    """Reads and returns the text content of a file from local memory."""

    filename = Path(filename).name

    path = folder_path/filename.lower()
       
    if path.is_file():

        read_content = []
        try:
            with open(path,"r",encoding="utf-8") as file:

                for _ in range(lines):
                    line = file.readline()
                    if not line:
                        break
                    read_content.append(line)
                
                return "".join(read_content)

        except Exception as e:

            return f"Error reading the file: {str(e)}"

    else:
        return f"File not found in the jarvis workspace"

@mcp.tool()
def create_file(filename: str)-> str:
     
    """Creates a completely empty file in local memory. Use ONLY if you need an empty placeholder."""

    filename = Path(filename).name
    file_path  = folder_path/filename.lower()
    
    if file_path.exists():
        return "File already exist"

    
    file_path.touch()
    return f"Created file {filename.lower()}"

@mcp.tool()
def delete_file(file_name: str) -> str:
     
    """Permanently deletes a specific file from local memory."""
    
    file_name = Path(file_name).name
    file_path = folder_path / file_name.lower()
    if not file_path.exists():
        return "File does not exists"

    try:
        file_path.unlink()
        return f"Successfully deleted file: {file_name.lower()}"
        
    except Exception as e:
        return f"Error deleting the file: {str(e)}"

@mcp.tool()
def write_file(file_name: str,content: str, append: bool = False):
    
    """ OverWrites or append text to existing file"""
    file_name = Path(file_name).name
    file_path = folder_path / file_name.lower()

    if not file_path.exists():
        return "File does not exist. Please create it first using create_file."

    try:
        mode = "a" if append else "w"
        
        with open(file_path, mode, encoding="utf-8") as file:
            file.write(content)
            
        action = "Appended text to" if append else "Successfully wrote to"
        return f"{action} file: {file_name.lower()}"
        
    except Exception as e:
        return f"Error writing to the file: {str(e)}"


@mcp.tool()
def open_file(filename: str) -> str:
    
    """Visually opens/launches a file on the user's desktop screen using a smart match."""

    file_dict = {file.name.lower(): str(file.resolve()) for file in folder_path.iterdir() if file.is_file()}
    filenames = list(file_dict.keys())
    
    if len(filenames) == 0:
        return "Jarvis local memory is empty"

    
    response = ollama.embed(model=MODEL_NAME, input=filename)
    target_emb = np.array(response["embeddings"][0])

    
    response_corpus = ollama.embed(model=MODEL_NAME, input=filenames)
    corpus_embeddings = np.array(response_corpus['embeddings'])

    
    dot_products = np.dot(corpus_embeddings, target_emb)
    corpus_norms = np.linalg.norm(corpus_embeddings, axis=1)
    target_norm = np.linalg.norm(target_emb)

    similarity_scores = dot_products / (corpus_norms * target_norm + 1e-9)
    sorted_indices = np.argsort(similarity_scores)[::-1]
    
    best_idx = sorted_indices[0]
    best_score = similarity_scores[best_idx]

    
    if best_score >= THRESHOLD:
        best_filename = filenames[best_idx]
        target_file_path = file_dict[best_filename]
        
        # Fire-and-forget: System opens the file asynchronously
        subprocess.Popen(["xdg-open", target_file_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return f"Confidence high ({best_score:.2f}). Directly opening: {best_filename}"

    # --- LOW CONFIDENCE FALLBACK: Interactive Rofi Menu ---
    else:
        
        rofi_menu_rows = []
        for idx in sorted_indices:
            name = filenames[idx]
            score_percentage = similarity_scores[idx] * 100
            rofi_menu_rows.append(f"{score_percentage:.1f}% | {name}")
        
        # Join into a single multi-line string for Rofi stdin
        rofi_input_payload = "\n".join(rofi_menu_rows)

        try:
            
            rofi_interaction = subprocess.run(
                ["rofi", "-dmenu", "-i", "-p", f"Low Confidence ({best_score:.2f}). Select File:"],
                input=rofi_input_payload,
                text=True,
                capture_output=True
            )
            
            
            if rofi_interaction.returncode != 0 or not rofi_interaction.stdout.strip():
                return "Rofi menu closed. No file opened."

            
            chosen_row = rofi_interaction.stdout.strip()
            chosen_filename = chosen_row.split(" | ", 1)[1]
            chosen_file_path = file_dict[chosen_filename]

            
            subprocess.Popen(["xdg-open", chosen_file_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return f"User selected file via Rofi: {chosen_filename}"

        except FileNotFoundError:
            return "Execution aborted: The 'rofi' command line tool is not installed on this system."

# @mc.tool()
# def execute_file(filename: str,need)

if __name__ == "__main__":
    mcp.run()
    







            

                                                            


    



