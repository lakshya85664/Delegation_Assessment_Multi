# Delegation Assessment

## Project Overview

This project implements a small multi-agent delegation system for a simulated inventory-management database recommendation task. A central Coordinator assigns work to specialized agents, routes structured messages, passes context between workers, detects conflicting recommendations, and applies an explicit rule to resolve the conflict.

The scenario is illustrative. The agents use predefined assessment logic and supplied requirements; they do not perform live database research or benchmark database products.

## Objectives

- Define structured messages with sender, receiver, task, payload, status, result, and error fields.
- Implement specialized worker agents with clear responsibilities.
- Allow the Coordinator to select a worker explicitly and delegate a task.
- Support a worker-to-worker handoff that carries the original requirements and the previous worker's result.
- Detect inconsistent recommendations and resolve them using a transparent, requirements-based rule.
- Test normal operation and invalid inputs.

## Architecture

| Component | Responsibility |
|---|---|
| `messages.py` | Defines and validates the structured `Message` object. |
| `workers/base_worker.py` | Defines the common worker interface. |
| `workers/researcher_agent.py` | Produces a simulated MongoDB recommendation. |
| `workers/reviewer_agent.py` | Independently produces a simulated SQLite recommendation. |
| `coordinator.py` | Registers workers, delegates tasks, performs handoffs, detects conflicts, and resolves them. |
| `main.py` | Runs the end-to-end scenario and writes execution evidence. |
| `tests/` | Contains automated tests for messages, workers, coordination, and edge cases. |
| `outputs/execution_evidence.json` | Stores the workflow result, message history, trace, and execution summary. |

## Workflow

1. The Coordinator receives the inventory application requirements.
2. It delegates the initial recommendation task to the Researcher.
3. The Researcher returns a MongoDB recommendation.
4. The Coordinator hands the Researcher's result and the original requirements to the Reviewer.
5. The Reviewer returns an independent SQLite recommendation.
6. The Coordinator detects that the recommendations differ.
7. The Coordinator applies the decision rule and records the outcome.
8. The application saves a JSON evidence file.

## Conflict Resolution Rule

- If product attributes may change over time, select MongoDB because its document model supports flexible product structures.
- Otherwise, if transaction support is required, select SQLite for the example's structured transactional workload.
- If neither condition provides a clear basis, mark the decision as unresolved instead of guessing.
- If all workers recommend the same option, record an agreement.

This is a simplified teaching rule for the supplied scenario, not a universal database-selection recommendation. Real projects should assess data relationships, consistency needs, concurrency, deployment, operational constraints, scale, and team expertise.

## Example Execution

**Input requirements**
- Application: Inventory Management
- Size: Small
- Product attributes: May change over time
- Transaction support: Required

**Worker outputs**
- Researcher: MongoDB (simulated confidence 0.82)
- Reviewer: SQLite (simulated confidence 0.76)

**Coordinator outcome**
- Conflict detected: Yes
- Resolution status: Resolved
- Selected option: MongoDB
- Messages exchanged: 4
- Trace events: 7

## Setup and Execution

Run these commands from the project directory in Windows Command Prompt.

```cmd
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python main.py
```

The application creates or updates `outputs\execution_evidence.json`.

## Run Tests

```cmd
python -m pytest -v
```

The completed assessment run reported **23 passed**. The tests cover message validation, worker behavior, explicit delegation, invalid worker selection, handoff, conflict resolution, complete workflow execution, and edge cases.

## Project Structure

```text
Delegation_Assessment/
│   main.py
│   coordinator.py
│   messages.py
│   requirements.txt
│   .gitignore
│   README.md
│
├── workers/
│   ├── __init__.py
│   ├── base_worker.py
│   ├── researcher_agent.py
│   └── reviewer_agent.py
│
├── tests/
│   ├── test_messages.py
│   ├── test_workers.py
│   ├── test_coordinator.py
│   └── test_edge_cases.py
│
└── outputs/
    └── execution_evidence.json
```

## Limitations

- Recommendations are deterministic simulated outputs, not live research.
- Confidence values are illustrative and are not calibrated probabilities.
- The conflict rule is intentionally narrow and tailored to the exercise requirements.
- The system runs locally and does not use external APIs or persistent agent memory.

## Reflection

Building this delegation assessment helped me understand how a multi-agent workflow differs from a single function or a single LLM call. The Coordinator is responsible for assigning work, maintaining the communication flow, and combining worker outputs, while each specialized worker has a focused responsibility. Separating these responsibilities made the workflow easier to inspect and test.

The structured Message object was an important part of the implementation. It provides a consistent contract for communication by carrying the sender, receiver, task, payload, status, result, and error information. This makes delegation and handoff explicit instead of relying on loosely formatted text. The handoff exercise also demonstrated how one worker's result can become context for another worker without removing the second worker's independent role.

The conflict-resolution stage was especially useful. The Researcher and Reviewer intentionally produced different database recommendations. Rather than accepting the first response, the Coordinator detected the disagreement and applied a documented rule based on the supplied requirements. The unresolved outcome for insufficient requirements is also important because a reliable system should not manufacture certainty when the available information does not justify a decision.

Finally, writing automated tests for successful paths and invalid inputs improved confidence in the implementation. The final suite reported 23 passing tests. Overall, this project provided practical experience with specialization, delegation, message passing, handoffs, coordination, conflict handling, and evidence generation. It also highlighted that real-world agent systems need stronger validation, richer decision criteria, observability, and safeguards before being used for consequential decisions.
