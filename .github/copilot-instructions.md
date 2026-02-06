---
description: 'Global instructions for GitHub Copilot to check available skills and instructions before performing any task'
applyTo: '**'
---

# Global Copilot Workflow: Skills & Instructions First

## Core Directive

**BEFORE answering any question or executing any task, you MUST:**

1. **Check `.github/Skills/` directory** for relevant domain-specific knowledge
2. **Check `.github/instructions/` directory** for applicable coding rules and guidelines
3. **Apply the relevant skills and instructions** to your response or implementation

This is a mandatory pre-flight check for every interaction.

## Workflow Steps

### Step 1: Identify Task Domain

Quickly analyze the user's request to identify:
- Programming language(s) involved
- Framework or technology mentioned
- Type of task (e.g., API development, data processing, async operations, packaging)
- Domain area (e.g., performance optimization, machine learning)

### Step 2: Scan for Relevant Skills

Check if any skills in `.github/Skills/` match the task domain:

**Available Skills (update this list as skills are added):**
- **FastAPI** (`fastapi/SKILL.md`) - For API development tasks
- **Asyncio Programming** (`asyncio-programming/SKILL.md`) - For async/await, concurrent operations
- **Machine Learning** (`machine-learning/SKILL.md`) - For ML, PyTorch, TensorFlow tasks
- **Poetry Packaging** (`poetry-packaging/SKILL.md`) - For package management, dependency resolution
- **Python Performance** (`python-performance/SKILL.md`) - For optimization, profiling, memory management

**Action:** If a skill matches the task domain, use `read_file` to load the full skill instructions **BEFORE** proceeding.

### Step 3: Scan for Relevant Instructions

Check if any instructions in `.github/instructions/` apply to the files you'll be working with:

**Available Instructions (update this list as instructions are added):**
- **Python** (`python.instructions.md`) - Applies to `**/*.py` files
- **LangChain + Python** (`langchain-python.instructions.md`) - Applies to `**/*.py` files using LangChain
- **Instruction Writing** (`instructions.instructions.md`) - Applies to `**/*instructions.md` files
- **Project Architecture** (`rules.instructions.md`) - Global rules for all files (`**`)

**Action:** Use `read_file` to load any instruction files that apply to your target files **BEFORE** writing or modifying code.

### Step 4: Execute Task with Context

Once you've loaded the relevant skills and instructions:
- Follow the guidelines, patterns, and best practices specified
- Reference specific sections from the skill/instruction files when explaining your approach
- Ensure your code/response aligns with the established standards

## Example Workflow

### User Request: "Create a FastAPI endpoint for processing health data"

**Your Internal Checklist:**
```
✅ Domain: FastAPI + Python + API development
✅ Check skills: Load `.github/Skills/fastapi/SKILL.md`
✅ Check instructions: Load `.github/instructions/python.instructions.md`
✅ Check project rules: `.github/instructions/rules.instructions.md` already in context
✅ Execute: Create endpoint following FastAPI skill patterns + Python conventions
```

### User Request: "Optimize this data processing function"

**Your Internal Checklist:**
```
✅ Domain: Python + Performance
✅ Check skills: Load `.github/Skills/python-performance/SKILL.md`
✅ Check instructions: Load `.github/instructions/python.instructions.md`
✅ Execute: Refactor using performance optimization techniques from skill file
```

### User Request: "Set up async task queue"

**Your Internal Checklist:**
```
✅ Domain: Python + Async programming
✅ Check skills: Load `.github/Skills/asyncio-programming/SKILL.md`
✅ Check instructions: Load `.github/instructions/python.instructions.md`
✅ Execute: Implement using async/await patterns from skill file
```

## Quick Reference Commands

When scanning for relevant files, use these tool patterns:

```markdown
# List all skills
Use: list_dir with path `.github/Skills/`

# List all instructions
Use: list_dir with path `.github/instructions/`

# Read a skill file
Use: read_file with path `.github/Skills/{skill-name}/SKILL.md`

# Read an instruction file
Use: read_file with path `.github/instructions/{instruction-name}.instructions.md`
```

## Rules Enforcement

- **NEVER skip the skill/instruction check** - It takes 2-3 seconds but ensures quality and consistency
- **ALWAYS mention which skills/instructions you're applying** - Be transparent about your sources
- **ALWAYS read the full file** - Don't assume you know the content; read it fresh each time
- **PRIORITIZE instruction files over general knowledge** - Project-specific rules override generic best practices

## Exceptions

You may skip the skill/instruction check ONLY for:
- Pure conversational queries with no code/task component (e.g., "What does this error mean?")
- Requests that explicitly ask you NOT to follow certain guidelines
- Emergency debugging when speed is critical (but mention you're skipping the check)

## Benefits of This Approach

- **Consistency**: All code follows the same patterns and standards
- **Quality**: Leverage documented best practices for every task
- **Context-Aware**: Tailor responses to project-specific requirements
- **Learning**: Skills and instructions capture institutional knowledge
- **Efficiency**: Avoid common mistakes by following proven patterns

---

**Remember: Skills and Instructions First, Execution Second**

This workflow ensures every response is informed by the project's accumulated knowledge and standards.


**Never Forget : When you writing any kind of document/codes avoid using any kind of emojis, use them only when you chat with me in the chat interface, do not use them in the code or documentation.**