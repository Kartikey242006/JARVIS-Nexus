import os
from typing import Literal
from dotenv import load_dotenv
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from state import AgentState, CEOInitialPlanner, CEORouterAgent, SubTask
from file_worker.worker import file_worker_function
from system_worker.worker import system_worker_function
from research_worker.worker import research_worker_function
from writer_worker.worker import writer_worker_function
from session_manager import SessionManager
import asyncio

load_dotenv()

manager = SessionManager(db_path="jarvis_db",thread_id="jarvis_session_001")


def ceo_router_node(state: AgentState) -> dict:
    """
    THE EXECUTIVE PLANNER & ROUTER:
    On turn 1, it builds the structural multi-step queue roadmap.
    On subsequent turns, it evaluates progress and pushes the queue index forward.
    """
    
    llm = ChatGoogleGenerativeAI(model="gemma-4-31b-it", temperature=0.1)
    
    queue = state.get("subtasks_queue", [])
    index = state.get("current_task_index", 0)
    history = state.get("completed_milestones", [])

    if not queue:
        print("\n[👔 CEO]: Booting workspace thread. Generating structured execution layout...")
        structured_planner = llm.with_structured_output(CEOInitialPlanner)
        
        briefing_prompt = (
            f"You are the Lead Architect of JARVIS.\n"
            f"Analyze the user's objective and split it into an exact, ordered sequence of subtasks "
            f"using our target specialist worker network.\n\n"
            f"Worker Directory:\n"
            f"- system_worker: Executes arbitrary shell commands on parrot os,perform basic system functions like volume,brightness in parrot os via /bin/bash "
            f"- research_worker: Scrapes web/academic sources, aggregates technical documentation, and extracts precise vulnerability specifications; prioritize accuracy and source citation..\n"
            f"- writer_worker: Content summarization, stylistic adaptation, creative writing, code generation, and code compilation check.\n"
            f"- file_worker: File system management, including opening, reading, creating, and deleting operations.\n\n"
            f"[USER INPUT TARGET]: {state['user_input']}"
        )
        
        plan_meta = structured_planner.invoke(briefing_prompt)
        
        
        compiled_queue = [task.model_dump() for task in plan_meta.plan_checklist]
        
        first_step = compiled_queue[0]
        first_step["status"] = "active"
        
        new_log = f"Plan initialized. Step 1 assigned to {first_step['assigned_worker']}: '{first_step['instruction']}'"
        
        return {
            "subtasks_queue": compiled_queue,
            "current_task_index": 0,
            "next_worker": first_step["assigned_worker"],
            "current_task_assignment": first_step["instruction"],
            "completed_milestones": history + [new_log]
        }


    print(f"\n[👔 CEO]: Evaluating output data logs from step counter ID index ({index})...")
    structured_router = llm.with_structured_output(CEORouterAgent,method="json_mode")
    
    evaluation_brief = (
        f"Analyze the progress matrix to determine if the active task was accomplished successfully.\n\n"
        f"Global Objective: {state['user_input']}\n"
        f"Last Active Task Assignment: {state['current_task_assignment']}\n"
        f"Latest Worker Output Payload: {state.get('worker_output', 'None')}\n\n"
        f"Decide if we can advance the queue checklist safely ('continue_queue'), "
        f"if we need to troubleshoot an error ('reroute_correction'), or close execution ('terminate_workflow')."
    )
    
    decision = structured_router.invoke(evaluation_brief)
    
   
    mutable_queue = list(queue)
    mutable_queue[index]["status"] = "completed"
    
    next_index = index + 1
    
    
    if decision.action_directive == "terminate_workflow" or next_index >= len(mutable_queue):
        print("[👔 CEO]: Checklist fully executed. Shutting down graph execution topology safely.")
        return {
            "next_worker": "end",
            "subtasks_queue": mutable_queue,
            "completed_milestones": history + ["Workflow completely finished successfully."]
        }
        
    
    next_step = mutable_queue[next_index]
    next_step["status"] = "active"
    
    advancement_log = f"Advanced to Step {next_index + 1} -> {next_step['assigned_worker']}: '{next_step['instruction']}'"
    print(f"[👔 CEO]: {advancement_log}")
    
    return {
        "current_task_index": next_index,
        "subtasks_queue": mutable_queue,
        "next_worker": next_step["assigned_worker"],
        "current_task_assignment": next_step["instruction"],
        "completed_milestones": history + [advancement_log]
    }

async def system_worker_node(state: AgentState) -> dict:

    queue = state.get("subtasks_queue", [])
    index = state.get("current_task_index", 0)
    current_task = queue[index] if 0 <= index < len(queue) else {}
    
    # 2. Extract inputs
    instruction = state["current_task_assignment"]
    input_key = current_task.get("input_key") 
    output_key = current_task.get("output_key")
    
    result = await system_worker_function(state["current_task_assignment"],input_key,output_key)
    return {
          "worker_output": result["worker_output"],
          "completed_milestones": state.get("completed_milestones", []) + [state["current_task_assignment"]]
    }


    

async  def research_worker_node(state: AgentState) -> dict:

    queue = state.get("subtasks_queue", [])
    index = state.get("current_task_index", 0)

    current_task = queue[index] if 0 <= index < len(queue) else {}
    
    # 2. Extract inputs
    instruction = state["current_task_assignment"]
    input_key = current_task.get("input_key") 
    output_key = current_task.get("output_key")
    
    result = await research_worker_function(state["current_task_assignment"],input_key,output_key)

    return {
          "worker_output": result["worker_output"],
          "completed_milestones": state.get("completed_milestones", []) + [state["current_task_assignment"]]
    }
    

async def writer_worker_node(state: AgentState) -> dict:

    queue = state.get("subtasks_queue", [])
    index = state.get("current_task_index", 0)

    current_task = queue[index] if 0 <= index < len(queue) else {}
    
    # 2. Extract inputs
    instruction = state["current_task_assignment"]
    input_key = current_task.get("input_key") 
    output_key = current_task.get("output_key")
    
    result = await writer_worker_function(state["current_task_assignment"],input_key,output_key)

    return {
          "worker_output": result["worker_output"],
          "completed_milestones": state.get("completed_milestones", []) + [state["current_task_assignment"]]
    }

async def file_worker_node(state: AgentState) -> dict:

    queue = state.get("subtasks_queue", [])
    index = state.get("current_task_index", 0)

    current_task = queue[index] if 0 <= index < len(queue) else {}
    
    # 2. Extract inputs
    instruction = state["current_task_assignment"]
    input_key = current_task.get("input_key") 
    output_key = current_task.get("output_key")
    
    result = await file_worker_function(state["current_task_assignment"],input_key,output_key)

    return {
          "worker_output": result["worker_output"],
          "completed_milestones": state.get("completed_milestones", []) + [state["current_task_assignment"]]
    }
    


# def router_switch_edge(state: AgentState) -> Literal["research_worker", "writer_worker", "file_worker", "__end__"]:
def router_switch_edge(state: AgentState) -> Literal["system_worker","file_worker","writer_worker","research_worker" "__end__"]:
    """Deterministic routing rails engine tracking state variables"""
    target = state.get("next_worker", "end")
    if target == "end" or target == "__end__":
        return END
    return target



workflow = StateGraph(AgentState)

workflow.add_node("ceo_router", ceo_router_node)
workflow.add_node("research_worker", research_worker_node)
workflow.add_node("writer_worker", writer_worker_node)
workflow.add_node("file_worker", file_worker_node)
workflow.add_node("system_worker",system_worker_node)

workflow.set_entry_point("ceo_router")


workflow.add_conditional_edges(
    "ceo_router",
    router_switch_edge,
    {
        "research_worker": "research_worker",
        "writer_worker": "writer_worker",
        "file_worker": "file_worker",
        "system_worker":"system_worker",
        END: END
    }
)


workflow.add_edge("research_worker", "ceo_router")
workflow.add_edge("writer_worker", "ceo_router")
workflow.add_edge("system_worker","ceo_router")
workflow.add_edge("file_worker", "ceo_router")


jarvis_runtime = workflow.compile(checkpointer=manager.checkpointer)


async def main():

    await manager.setup()
    jarvis_runtime = workflow.compile(checkpointer=manager.checkpointer)

    config = manager.start_session()

    
    initial_input = input("\n🤖 JARVIS > Enter your command: ").strip()
    
    # Initialize the state
    initial_state = {
        "user_input": initial_input,
        "subtasks_queue": [],
        "current_task_index": 0,
        "completed_milestones": []
    }
    
    # Define the thread configuration
    config = {"configurable": {"thread_id": "jarvis_session_001"}}
    
    print("🚀 Starting JARVIS Runtime...")
    
    # Pass the config to the ainvoke method
    result = await jarvis_runtime.ainvoke(initial_state, config=config)
    
    print("\n✅ Execution Finished.")
    print(f"Final Milestones: {result.get('completed_milestones', [])}")
     
    state = result
    queue = state.get("subtasks_queue", [])
    print(f"\n--- Current Subtask Queue ({len(queue)} items) ---")
    for i, task in enumerate(queue):
        print(f"\n--- Subtask {i} ---")
        print(task)
    await manager.end_session(tier="Light")
# Run the async main
if __name__ == "__main__":
    asyncio.run(main())