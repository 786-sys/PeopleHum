\# AI Game Master – The Tideglass Signal



An AI-powered text adventure game developed as part of the PeopleHum technical assessment. The game combines natural-language interaction, local LLM-based interpretation and narration, and a deterministic game engine to ensure that game rules and state transitions remain consistent.



\## Features



\- Natural-language commands for interacting with the game world.

\- Hybrid command parsing with deterministic handling of supported commands and LLM fallback for free-form inputs.

\- Local AI inference using Ollama and Qwen3:1.7B.

\- AI-generated narrative responses.

\- Deterministic game engine for movement, inventory, item interactions, NPCs, shops and game progression.

\- Persistent game state with save/load functionality.

\- Live game-state panel and developer debugging view.

\- Automated tests and AI evaluation framework.



\## Tech Stack



\- \*\*Frontend:\*\* HTML, CSS, JavaScript

\- \*\*Backend:\*\* Python, FastAPI

\- \*\*LLM:\*\* Ollama, Qwen3:1.7B

\- \*\*Storage:\*\* SQLite

\- \*\*Testing:\*\* Automated regression tests and evaluation scripts



\## Running the Project



\### Prerequisites



\- Python installed

\- Ollama installed

\- Qwen3:1.7B model downloaded



\### 1. Download the model



```bash

ollama pull qwen3:1.7b

```



\### 2. Start Ollama



Ensure Ollama is running locally.



\### 3. Start the game



Run:



```bash

run.bat

```



\### 4. Open the game



Navigate to:



http://localhost:8000



\## Testing



Run the automated test suite:



```bash

test.bat

```



\## AI Evaluation



The pure-Qwen baseline was evaluated using Qwen3:1.7B running locally on CPU-only hardware.



| Metric | Result |

|---|---:|

| Action Accuracy | 65.08% |

| Rule Violations | 0 |

| State Match | 52.38% |

| P90 Turn Latency | 16.387 seconds |

| Winning Walkthrough | Not completed |



A hybrid parsing improvement was subsequently implemented to improve handling of supported commands while retaining LLM-based handling for free-form inputs. The hybrid parser passed 63 automated regression tests. Its full live-model evaluation remains pending.



\## Project Structure



```text

AI-Assesment-PeopleHum/

├── Application/

│   ├── backend/

│   ├── frontend/

│   ├── game/

│   ├── eval/

│   └── scripts/

├── Product\_Brief.md

├── Decisions\_Log.md

├── AI\_Usage\_Log.md

└── README.md

```



\## Developer



\*\*Taha Sayyed\*\*



GitHub: https://github.com/786-sys



