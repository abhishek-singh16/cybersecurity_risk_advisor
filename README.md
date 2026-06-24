# Cybersecurity Risk Advisor - Learn LangGraph Step by Step

A beginner-friendly LangGraph project that generates a personalised cybersecurity
risk assessment report based on a user's system or app description.

The project demonstrates a clear LangGraph pattern:

```text
[System Description]
        |
        v
  read_system_info
        |
        +--> identify_vulnerabilities ----+
        +--> assess_data_exposure --------+--> evaluate_risk_level
        +--> recommend_safeguards --------+          |
                                               conditional
                                           /               \
                              standard_security_report   high_risk_security_report
                                           |               |
                                          END             END
```

---

## What This Project Does

A user enters a description of their system or app such as:

- `I have a Flask web app on AWS EC2 with a PostgreSQL database`
- `A static blog deployed to GitHub Pages with no backend`
- `An internal dashboard behind a corporate VPN with SSO and MFA`

The graph then:

1. Reads and acknowledges the system description.
2. Runs three specialist analysis nodes in parallel:
   - vulnerability identifier
   - data exposure assessor
   - safeguards recommender
3. Uses a decision node to determine whether the system is:
   - standard risk, or
   - high risk
4. Routes to the correct final report node.
5. Prints the personalised security report and message log.

---

## LangGraph Concepts Covered

| Concept | Where It Appears |
|---|---|
| State | `CyberSecurityAnalysis` Pydantic model |
| Nodes | `read_system_info`, `identify_vulnerabilities`, `assess_data_exposure`, `recommend_safeguards`, `evaluate_risk_level`, `standard_security_report`, `high_risk_security_report` |
| Parallel execution | Three specialist nodes run after `read_system_info` |
| Fan-in | All three specialist outputs flow into `evaluate_risk_level` |
| Conditional edges | `route_after_decision` sends the graph to standard or high risk report |
| Final output | `standard_security_report` or `high_risk_security_report` |
| Message accumulation | `messages: Annotated[list, operator.add]` |

---

## Project Files

```text
cybersecurity_risk_graph.py   Main LangGraph project
requirements.txt              Python dependencies
.env.example                  Example environment file
.gitignore                    Ignored local files
```

---

## Setup

### 1. Create and activate a virtual environment

```powershell
python -m venv venv
venv\Scripts\activate
```

On macOS/Linux:

```bash
python -m venv venv
source venv/bin/activate
```

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure your OpenAI API key

```powershell
copy .env.example .env
```

Edit `.env` and add your API key:

```text
OPENAI_API_KEY=sk-...
```

Never commit your real `.env` file.

### 4. Run the project

```powershell
python cybersecurity_risk_graph.py
```

---

## Expected Flow

Example input (high risk):

```text
I have a web app built with Flask running on an AWS EC2 instance.
It uses a PostgreSQL database with hardcoded credentials in the source code.
Users log in with username and password stored as plain MD5 hashes.
The app exposes a REST API with no rate limiting, and the EC2 security group
allows inbound traffic on all ports from 0.0.0.0/0.
There's no HTTPS — everything runs over HTTP on port 80.
```

Example input (standard risk):

```text
A simple personal blog built with Hugo (static site generator).
It is deployed to GitHub Pages with HTTPS enforced.
There is no login, no database, no backend, no API, no forms,
no user input, and no third-party scripts.
All content is public and read-only.
No sensitive data is collected or stored anywhere.
```

The graph will:

1. Read and summarise the system description.
2. Identify system vulnerabilities.
3. Assess data exposure risks.
4. Recommend safeguards.
5. Evaluate whether the system is high risk or standard risk.
6. Print the final security report.
7. Print the message log showing which nodes executed.

---

## Code Walkthrough

| Step | What Happens | File |
|---|---|---|
| 1 | Define `CyberSecurityAnalysis` | `cybersecurity_risk_graph.py` |
| 2 | Initialize `ChatOpenAI` | `cybersecurity_risk_graph.py` |
| 3 | Define graph node functions | `cybersecurity_risk_graph.py` |
| 4 | Define `route_after_decision` | `cybersecurity_risk_graph.py` |
| 5 | Add nodes and edges to `StateGraph` | `cybersecurity_risk_graph.py` |
| 6 | Compile graph as `agent` | `cybersecurity_risk_graph.py` |
| 7 | Run with `run_cybersecurity_analysis()` | `cybersecurity_risk_graph.py` |

---

## Important Note

This is a learning project, not a professional security audit tool. The output is
meant for educational purposes and general awareness only. For production systems,
critical infrastructure, or compliance requirements, consult a qualified
cybersecurity professional or conduct a formal penetration test.

---

## Key Takeaways

1. State holds the data that travels through the graph.
2. Nodes are normal Python functions that read state and return updates.
3. Parallel execution happens when one node connects to multiple next nodes.
4. Fan-in happens when multiple nodes connect into one later node.
5. Conditional edges let the graph choose the next path at runtime.
