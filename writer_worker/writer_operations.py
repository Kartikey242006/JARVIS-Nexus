import asyncio
import os
import subprocess
from mcp.server.fastmcp import FastMCP
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_ollama import ChatOllama
from dotenv import load_dotenv
from pydantic import BaseModel,Field
import ast

class PolishedTextSchema(BaseModel):
    polished_text: str = Field(description="The newly rewritten and edited output text block.")

load_dotenv()

class CodeGenerationSchema(BaseModel):
    explanation: str = Field(description="A brief architectural summary of the generated logic.")
    code: str = Field(description="The functional, production-ready Python script with NO markdown formatting or backticks.")


mcp = FastMCP("JARVIS-WRITER-OPERATIONS")

@mcp.tool()
def content_summarizer(text_content: str) -> str:

    text_content = text_content.strip()
    if not text_content:
        return "The given content is empty"

    llm = ChatOllama(
          model="llama3.2:latest",
          temperature=0.2,
    )

    chunk_size = 3000
    chunks = [text_content[i:i+chunk_size] for i in range(0,len(text_content),chunk_size)]
    
    summary = ""

    for chunk in chunks:
        prompt = f"summarize the follow text consisely: \n\n{chunk}"
        response = llm.invoke(prompt)

        summary = summary + " " + response.content
        
    return summary.strip()

@mcp.tool()
def content_stylist(user_text: str,user_tone: str) -> str:
    """
    Acts as an editor to fix grammatical errors, improve flow, and adjust the 
    tone of any written document, report, or text block.
    """

    llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0.3)
    structured_llm = llm.with_structured_output(PolishedTextSchema)
    
    prompt = (
        f"Rewrite and polish the following text block. Adjust the stylistic tone to be strictly: {user_tone}.\n"
        "Fix all spelling, syntax, punctuation, and readability flow issues while maintaining the core message.\n\n"
        f"[ORIGINAL TEXT]:\n{user_text}"
    )
    result =  structured_llm.invoke(prompt)
    return result.polished_text

@mcp.tool()
def content_writer(user_text: str,content_type: str,user_tone: str) -> str:

    """
    Generates creative compositions, including stories, essays, and hypothetical 
    scenarios. Use this when the user requests creative, narrative, or 
    subjective content. 
    
    Args:
        user_text: The topic, prompt, or outline for the content.
        content_type: The format of the content (e.g., 'story', 'essay', 'hypothetical_analysis').
        user_tone: The required stylistic voice (e.g., 'formal', 'dramatic', 'analytical', 'noir').
    """
    
    prompt = f"""
    Act as a creative writer.
    Task: Write a {content_type} about {user_text}.
    Tone: {user_tone}.
    
    Ensure the structure is appropriate for a {content_type} and follows the {user_tone} tone strictly.
    """


    llm = ChatGoogleGenerativeAI(model="gemini-3.1-flash-lite", temperature=0.3)
    result = llm.invoke(prompt)


    return str(result.content)

@mcp.tool()
def code_generator(user_request_prompt: str)->CodeGenerationSchema:
    """Generate the code for the task given"""

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.1-flash-lite",
        temperature=0.2
    )
    
    structured_llm = llm.with_structured_output(CodeGenerationSchema)

    system_instruction = (
        "You are an automated, silent software engineering backend engine. Your task is to output functional, "
        "defensive Python code  based on the user's requirements.\n\n"
        "Strict Rules:\n"
        "1. Do not include any  introductions, markdown wrapping, or commentary.\n"
        
    )
    
    prompt = f"{system_instruction}\n\nUser Task Request: {user_request_prompt}"
    
    result = structured_llm.invoke(prompt)
    return {"explanation": result.explanation,
            "code":result.code}

@mcp.tool()
def compile_guardrail(code_string: str) -> tuple[bool,str]:

    """
    STATIC GUARDRAIL: Instantly verifies if the generated code string 
    is syntactically valid without running it.
    
    Returns:
        (True, "Success Message") if valid.
        (False, "Detailed Compiler Log") if broken.
    """

    try:
        ast.parse(code_string)
        return True, "Code passed structural syntax validation."
        
    except SyntaxError as e:
        
        error_diagnostic = (
            f"SyntaxError on line {e.lineno}, column {e.offset}: {e.msg}\n"
            f"Faulty Line Snippet: {e.text.strip() if e.text else 'Unknown'}"
        )
        return False, error_diagnostic


if __name__ == "__main__":
    mcp.run(transport="stdio")


   