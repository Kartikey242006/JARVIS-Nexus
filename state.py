from pydantic import BaseModel, Field
from typing import TypedDict, Optional, List,Dict,Literal



class SubTask(BaseModel):
    """
    The strict structural blueprinted specification for a single 
    executable step inside the JARVIS project execution queue.
    """

    task_id: int = Field(
         description="The chronological sequence order index of the task milestone (e.g., 1, 2, 3)."

    )

    assigned_worker: Literal["research_worker","writer_worker","file_worker","system_worker"] = Field(
        description = "The designated subordinate specialized worker node targeted to handle this scope phase."
    )
    instruction: str = Field(
        description="The isolated, clean instruction string written explicitly for the target worker—free of unrelated global fluff."
    )
    status: Literal["pending", "active", "completed", "failed"] = Field(
         default="pending",
         description = "The atomic state tracking descriptor for this explicit step boundary."
    )

    input_key: List[str] = Field(None, description="The Redis keys to fetch input data from.")
    output_key: Optional[str] = Field(None, description="The Redis key to store output data into.")


class CEOInitialPlanner(BaseModel):
    """
    STRUCTURED CAPTURE OBJECT (Boot Iteration)
    Forces Gemma 4 26B to function strictly as a software compiler, 
    decomposing the massive user request into a serialized roadmap array right out of the gate.
    """
    estimated_complexity: str = Field(
        description="A high-level engineering assessment summarizing architecture, technical barriers, and scope constraints."
    )
    plan_checklist: List[SubTask] = Field(
        description="The complete, prioritized step-by-step sequential breakdown of target subtasks to execute."
    )

class CEORouterAgent(BaseModel):
    """
    STRUCTURED CAPTURE OBJECT (Runtime Evaluation Iterations)
    Evaluates execution tracking and advances the queue index pointer statefully.
    """
    intent: str = Field(
        description="A concise summary mapping what milestone phase is currently being executed."
    )
    action_directive: Literal["continue_queue", "reroute_correction", "terminate_workflow"] = Field(
        description=(
            "The execution path flag. 'continue_queue' pops the next planned task in line; "
            "'reroute_correction' dynamically patches the flow due to a worker execution error; "
            "'terminate_workflow' cleanly shuts down the loop once all project goals match."
        )
    )
    justification: str = Field(
        description="Internal corporate reasoning detailing why this operational path was designated."
    )


class AgentState(TypedDict):
    """
    JARVIS SYSTEM RUNTIME STATE
    The authoritative, type-safe shared memory storage partition passed across 
    every active node and conditional routing edge in the LangGraph topology.
    """
    # 1. Primary Inbound Intention
    user_input: str                       # The raw, messy, or massive end-goal request typed by the human operator.

    # 2. Sequential Task Checklist Variables
    subtasks_queue: List[dict]            # The compiled registry of SubTask models (stored as deserialized dict instances).
    current_task_index: int               # The stateful active array pointer index tracking the current step item.
    
    # 3. Micro-Context Target Shifting Channels
    next_worker: str                      # The name string of the exact target graph node to execute next.
    current_task_assignment: str         # The filtered, explicit task instructions passed cleanly to the active worker.
    
    # 4. Shared Hot-Data Buffers
    worker_output: Optional[str]          # The raw execution data payload, code scripts, or JSON return results from the last active worker.
    completed_milestones: List[str]       # A running diagnostic trace ledger tracking historical node accomplishments.
    code_generated: Optional[str]
    # 5. Static Infrastructure Directory Mappings
    global_system_prompt: str             # Fixed high-level secure guardrails enforced globally across the graph lifecycle.
    worker_specific_prompts: Dict[str, str] # Profiles mapping each specialist worker's capability guidelines for the CEO's mapping matrix.