# JARVIS – Agentic Multi-Worker AI Operating Assistant

> An autonomous multi-agent AI system that plans, delegates, executes, evaluates, and remembers.
>
> Built with **LangGraph**, **LangChain**, **Gemini**, **MCP (Model Context Protocol)**, and a modular worker architecture.

---

## Overview

JARVIS is an agentic AI runtime designed around a real-world organizational model.

Instead of relying on a single LLM call, JARVIS operates through a hierarchy of specialized AI workers coordinated by a central executive agent.

The CEO agent decomposes a user goal into structured tasks, delegates them to specialized workers, evaluates outputs, maintains memory, and dynamically advances execution until the objective is completed.

This architecture enables:

- Multi-step reasoning
- Task decomposition
- Autonomous delegation
- Tool use
- System automation
- Persistent memory
- Semantic file retrieval
- Research-backed responses

---

# Architecture

```text
                              USER
                                │
                                ▼

                     ┌──────────────────┐
                     │    CEO ROUTER    │
                     │ Executive Agent  │
                     └──────────────────┘
                                │

        ┌───────────────┬───────────────┬───────────────┬───────────────┐
        │               │               │               │
        ▼               ▼               ▼               ▼

┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Research    │ │    Writer    │ │     File     │ │    System    │
│   Worker     │ │    Worker    │ │    Worker    │ │    Worker    │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
        │               │               │               │
        ▼               ▼               ▼               ▼

┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│ Research MCP │ │ Writer MCP   │ │  File MCP    │ │ System MCP   │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
        │               │               │               │

        ▼               ▼               ▼               ▼

  Tavily Search      Content Tools    File Tools     Bash Execution
  Crawl4AI           Code Generation  Semantic Open  Process Control
  Zenodo Search      Summarization    CRUD Ops       OS Automation

        └───────────────┬───────────────┬───────────────┘
                        │
                        ▼

                ┌────────────────┐
                │ Memory Server  │
                └────────────────┘
                        │
                        ▼

                text_registry.json
```

# Core Design Philosophy

Traditional assistants:

```text
User → LLM → Response
```

JARVIS:

```text
User
  ↓
Think
  ↓
Plan
  ↓
Delegate
  ↓
Execute
  ↓
Evaluate
  ↓
Store Memory
  ↓
Continue
  ↓
Complete
```

This transforms the system from a chatbot into an autonomous execution framework.

---

# Key Features

## Executive Planning Agent

The CEO Router acts as:

- Planner
- Scheduler
- Workflow Manager
- Progress Evaluator
- Routing Controller

Responsibilities:

- Break goals into subtasks
- Assign workers
- Monitor execution
- Determine next action
- Terminate workflows safely

---

## Research Worker

Research-focused autonomous agent.

### Capabilities

- Web Search
- Technical Search
- URL Scraping
- Information Synthesis
- Citation Gathering

### Powered By

- Tavily Search API
- Crawl4AI
- Zenodo API
- Gemini

### Workflow

```text
Query
  │
  ▼
Web Search
  │
  ▼
Relevant URLs
  │
  ▼
Deep Scraping
  │
  ▼
Technical Analysis
  │
  ▼
Summary Generation
```

---

## Writer Worker

Content engineering specialist.

### Capabilities

- Technical Documentation
- Content Writing
- Content Refinement
- Summarization
- Code Generation
- Compilation Validation

### Workflow

```text
Task
 │
 ▼
Generate Content
 │
 ▼
Refine / Validate
 │
 ▼
Store Artifact
```

---

## File Worker

Filesystem intelligence layer.

### Capabilities

- Create Files
- Read Files
- Write Files
- Delete Files
- Open Files

### Semantic File Retrieval

Unlike traditional file systems requiring exact names, JARVIS supports semantic matching.

Example:

```text
Open my reinforcement learning notes
```

Even if the actual filename is:

```text
rl_notes_final_v3.txt
```

JARVIS can locate it through embeddings.

### Powered By

- Ollama
- nomic-embed-text

### Workflow

```text
User Request
      │
      ▼
Embedding Generation
      │
      ▼
Similarity Search
      │
      ▼
Best Match
      │
      ▼
Open File
```

### Human-in-the-Loop Fallback

```text
AI Search
     ↓
Low Confidence
     ↓
Rofi Menu
     ↓
User Selection
```

---

## System Worker

OS-level automation specialist.

### Capabilities

- Bash Execution
- Application Launching
- Process Automation
- System Control
- Command Recovery

### Workflow

```text
Task
 │
 ▼
Execute Command
 │
 ▼
Verify Output
 │
 ▼
Success?
 ├── Yes → Return Result
 └── No  → Self Correct
```

### Features

- Async Execution
- Timeout Protection
- Output Verification
- Autonomous Recovery

---

# Memory Architecture

JARVIS uses artifact-based memory.

Instead of storing conversation messages, it stores meaningful outputs.

Examples:

```text
research_rl_summary
generated_python_code
file_open_success
linux_command_output
```

Stored in:

```text
text_registry.json
```

---

## Memory Operations

### Store Artifact

```python
add_artifact(key, content)
```

### List Artifacts

```python
get_key_for_data()
```

### Retrieve Artifact

```python
get_data_from_key_value(key)
```

---

# Workflow Lifecycle

## Example

User:

```text
Research the latest reinforcement learning techniques
and create a summary report.
```

### Step 1

CEO generates plan:

```text
1. Research latest RL techniques
2. Gather references
3. Summarize findings
4. Generate report
```

### Step 2

Research Worker executes:

```text
Web Search
Technical Search
URL Scraping
```

### Step 3

Results stored in memory.

### Step 4

Writer Worker generates final report.

### Step 5

CEO validates completion.

### Step 6

Workflow terminates.

---

# Project Structure

```text
jarvis/

├── main.py
├── state.py
│
├── research_worker/
│   ├── worker.py
│   └── web_server.py
│
├── writer_worker/
│   └── worker.py
│
├── system_worker/
│   ├── worker.py
│   └── sentinel_server.py
│
├── file_worker/
│   ├── worker.py
│   └── file_operations.py
│
├── memory_handler/
│   └── memory_functions.py
│
├── text_registry.json
├── .env
└── requirements.txt
```

---

# Technology Stack

## AI Frameworks

- LangGraph
- LangChain

## LLMs

- Google Gemini
- Gemma Models

## Agent Communication

- MCP (Model Context Protocol)

## Local AI

- Ollama
- nomic-embed-text

## Search & Research

- Tavily Search
- Crawl4AI
- Zenodo API

## Runtime

- Python 3.11+
- AsyncIO
- Pydantic

---

# Installation

## Clone Repository

```bash
git clone https://github.com/yourusername/jarvis.git

cd jarvis
```

## Create Virtual Environment

```bash
python -m venv venv
```

### Linux / macOS

```bash
source venv/bin/activate
```

### Windows

```bash
venv\Scripts\activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment Variables

Create a `.env` file:

```env
GOOGLE_API_KEY=YOUR_GOOGLE_API_KEY
TAVILY_API_KEY=YOUR_TAVILY_API_KEY
```

---

# Running JARVIS

```bash
python main.py
```

Example:

```python
initial_input = "open the file papo.txt"
```

---

# Example Execution

```text
User:
Open papo.txt

CEO:
Generate Plan

↓

File Worker:
Locate file

↓

File Operations:
Open file

↓

CEO:
Validate completion

↓

Workflow Complete
```

---

# 🚀 Future Roadmap

JARVIS is currently built around an agentic architecture with planning, memory, research, file operations, and system automation.

Future versions aim to evolve JARVIS into a highly optimized local-first cognitive operating system with advanced retrieval and memory infrastructures.

---

## 🧠 Advanced Semantic Memory Engine

### Vector Spaces → Binary Quadrants

The current architecture stores artifacts in structured memory.

Future versions will introduce high-performance semantic retrieval using vector embeddings and binary quantization.

#### Concept

The system converts the abstract meaning of text into a high-dimensional vector space.

Instead of preserving exact geometric distances, Binary Quantization transforms each dimension into a binary decision:

```text
Dimension > 0  → 1
Dimension ≤ 0  → 0
```

Example:

```text
Original Vector:

[0.83, -0.42, 1.12, -0.09]

Binary Representation:

[1, 0, 1, 0]
```

This enables:

- Massive memory reduction
- Faster retrieval
- Hardware-efficient similarity search

#### Computational Advantage

Traditional vector search:

```text
Cosine Similarity
=
Dot Product
+
Vector Norm Calculations
```

Binary retrieval:

```text
XOR
+
POPCNT
```

The CPU simply counts matching bits.

This transforms semantic search into a highly optimized bitwise computation.

---

## 📚 Compressed Knowledge Storage

### Burrows-Wheeler Transform (BWT)

Future versions will store textual memory using compressed indexing structures.

Instead of treating documents as plain text:

```text
Document
  ↓
Character Stream
```

JARVIS will transform text through the Burrows-Wheeler Transform.

BWT rearranges characters so that symbols frequently occurring together become adjacent.

Example:

```text
banana
  ↓
annb$aa
```

This transformation is fully reversible.

Benefits:

- Better compression
- Faster indexing
- Improved cache locality

---

### Wavelet Trees

After BWT transformation, JARVIS will organize text using Wavelet Trees.

Instead of traversing strings directly:

```text
Text Search
```

becomes:

```text
Rank(bit)
+
Select(bit)
```

operations over compact bit vectors.

Benefits:

- Extremely fast substring search
- Low memory footprint
- Efficient large-scale indexing

---

## ⚡ Ultra-Fast Fuzzy Matching

### Myers' Bit-Vector Algorithm

Future versions will replace traditional edit-distance calculations with Myers' Algorithm.

Instead of comparing characters one-by-one:

```text
kitten
sitten
```

the problem is transformed into bit-vector arithmetic.

Operations:

```text
AND
OR
XOR
SHIFT
```

Example:

```text
11101010
&
11001011
```

The CPU performs matching entirely at the register level.

Benefits:

- Fast typo correction
- Efficient fuzzy retrieval
- Low latency memory search

---

## 🏗 Long-Term Vision

The ultimate goal is to transform JARVIS from an agentic assistant into a complete cognitive operating layer capable of:

- Autonomous Planning
- Long-Term Memory
- Semantic Knowledge Retrieval
- Local-First Execution
- High-Performance Search
- Multi-Agent Collaboration
- OS-Level Automation

Future releases may incorporate:

- Vector Databases
- Binary Quantized Retrieval
- Wavelet Tree Indexes
- BWT Compression Pipelines
- Myers-Based Fuzzy Search
- RAG Architectures
- Vision Agents
- Voice Agents
- Distributed Agent Systems

---

> Goal: Build a scalable, memory-efficient, agentic operating assistant that combines modern AI reasoning with classic systems and information-retrieval algorithms.

# Why This Project Matters

Most AI assistants are response generators.

JARVIS is an execution framework.

It combines:

- Agentic Planning
- Autonomous Delegation
- Persistent Memory
- Tool Calling
- Research Pipelines
- Operating System Automation
- Semantic File Retrieval

into a unified architecture capable of solving complex multi-step objectives through coordinated AI workers.

---

# Author

**Kartikey**

B.Tech Computer Science Engineering NIT Patna and BS in Data Science IIT Madras

### Areas of Interest

- Agentic AI Systems
- Machine Learning
- Multi-Agent Architectures
- Autonomous Operating Assistants
- Workflow Automation
- Operating Systems