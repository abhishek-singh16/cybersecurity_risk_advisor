# =============================================================================
# Cybersecurity Risk Advisor -- A LangGraph Project
# =============================================================================
#
# Use Case: A user describes a system or app setup. The graph reviews security risks.

# Specialist Node 1 - identify_vulnerabilities
# Identify likely vulnerabilities.

# Specialist Node 2 - assess_data_exposure
# Assess sensitive data exposure.

# Specialist Node 3 - recommend_safeguards
# Recommend safeguards and best practices.

# Decision Node: Decide whether the setup is reasonably safe or high risk.

# Final Nodes: standard_security_report and high_risk_security_report.

# START
#   │
#   ▼
# [analyze_setup]          ← entry node: parses the system description
#   │
#   ├──────────────────────────────────────┐──────────────────────────────┐
#   ▼                                      ▼                              ▼
# [identify_vulnerabilities]   [assess_data_exposure]   [recommend_safeguards]
#   │                                      │                              │
#   └──────────────────────────────────────┴──────────────────────────────┘
#                                          │
#                                          ▼
#                                [evaluate_risk_level]   ← decision node (JSON output)
#                                          │
#                               ┌──────────┴──────────┐
#                               ▼                     ▼
#                    [standard_security_report]   [high_risk_security_report]
#                               │                     │
#                               └──────────┬──────────┘
#                                          ▼
#                                         END

# Example input string:
# [high risk]
"""I have a web app built with Flask running on an AWS EC2 instance.  It uses a PostgreSQL database with hardcoded credentials in the source code. Users log in with username and password stored as plain MD5 hashes. The app exposes a REST API with no rate limiting, and the EC2 security group allows inbound traffic on all ports from 0.0.0.0/0. There's no HTTPS — everything runs over HTTP on port 80."""

# [low risk]
"""A simple personal blog built with Hugo (static site generator). It is deployed to GitHub Pages with HTTPS enforced. There is no login, no database, no backend, no API, no forms, no user input, and no third-party scripts. All content is public and read-only. No sensitive data is collected or stored anywhere."""
# =============================================================================

import sys
import operator
import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END

sys.stdout.reconfigure(encoding="utf-8")
load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(message)s",
    level=logging.INFO
)

log = logging.getLogger(__name__)

class CyberSecurityAnalysis(BaseModel):
    system_description: str = ""
    vulnerabilities: str = ""
    data_exposure_assessment: str = ""
    safeguards: str = ""
    is_high_risk: bool = False
    risk_reason: str = ""
    final_report: str = ""
    messages: Annotated[list, operator.add] = []


llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

def read_system_info(state: CyberSecurityAnalysis) -> dict:
    log.info(f"Reading system description")
    response = llm.invoke(
        f"You are an expert cyber security risk analyser"
        f"A user has a system which is described as: '{state.system_description}'"
        f"Very plainly state that you have read the system description"
        f"Then give a one liner about what you think of this system from the perspective of cyber security."
        f"Give the output as a simple text only describing the system"
    )
    return {
        "messages": [f"[read_system_info] {response.content}"]
    }

# specialist node 1: to identify vulnerabilities
def identify_vulnerabilities(state: CyberSecurityAnalysis) -> dict:
    log.info(f"Identifying system vulnerabilities")
    response = llm.invoke(
        f"You are an expert cyber security vulnerability analyser. "
        f"You are given a system description: '{state.system_description}' "
        f"Based on the system description, identify the common system vulnerabilities that this system might have. "
        f"Provide your output in plain point wise manner. Give output as only the points like this - "
        f"[System Vulnerabilities:] - "
        f"1. ... "
        f"2. ... "
    )
    return {
        "vulnerabilities": response.content,
        "messages": [f"[identify_vulnerabilities] Completed"]
    }

# specialist node 2: to assess sensitive data
def assess_data_exposure(state: CyberSecurityAnalysis) -> dict:
    log.info(f"Assessing data exposure vulnerabilities")
    response = llm.invoke(
        f"You are an expert cyber security analyser specialising in data exposure vulnerabilities "
        f"For the system with this given description: '{state.system_description}', "
        f"formulate a list of common data exposure vulnerabilities like: CVEs, attach vectors, weak points, etc. "
        f"Provide your output in plain point wise manner. Give output as only the points like this - "
        f"[Data Exposure Vulnerabilities] - "
        f"1. ... "
        f"2. ... "
    )
    return {
        "messages": [f"[assess_data_exposure] Completed"],
        "data_exposure_assessment": response.content
    }

# specialist node 3: to recommend safeguards
def recommend_safeguards(state: CyberSecurityAnalysis) -> dict:
    log.info(f"Curating safeguard recommendations")
    response = llm.invoke(
        f"You are an expert cyber security analyser specialising in recommending safeguards against probable vulnerabilities. "
        f"For the system with this given description: '{state.system_description}', "
        f"formulate a list of common safeguard measures that must be recommended. "
        f"Provide your output in plain point wise manner. Give output as only the points like this - "
        f"[Recommendations] - \n"
        f"1. ... \n"
        f"2. ... \n"
    )
    return {
        "safeguards": response.content,
        "messages": [f"[recommend_safeguards] Completed"]
    }


def evaluate_risk_level(state: CyberSecurityAnalysis) -> dict:
    log.info(f"Evaluating the risk level")
    response = llm.invoke(
        f"You are an expert cyber security analyser. "
        f"For the system with this given description: '{state.system_description}', "
        f"Here are a few cyber security related assessment points curated by specialists - "
        f"[SYSTEM VULNERABILITIES] : {state.vulnerabilities} \n"
        f"[DATA EXPOSURE ASSESSMENT] : {state.data_exposure_assessment} \n"
        f"[RECOMMENDED SAFEGUARDS] : {state.safeguards} \n"
        f"[DECIDE] the risk level of the given system and provide the output"
        f"Reply STRICTLY in this JSON format (no other text):\n"
        f'{{"is_high_risk": true/false, "risk_reason": "<one line explanation>"}}'
        f"keep the is_high_risk flag to be true is the system is at high risk and false if it is not so high risk"
    )
    try:
        result = json.loads(response.content)
        is_high_risk = result['is_high_risk']
        reason = result['risk_reason']
    except (json.JSONDecodeError, KeyError) as e:
        is_high_risk = False
        reason = "Could not parse risk level from LLM output. Considering default: standard risk"
        log.warn(f"Error parsing json from LLM:{e}")
    return {
        "is_high_risk": is_high_risk,
        "report_reason": reason,
        "messages": [f"[evaluate_risk_level] is_high_risk={is_high_risk}"]
    }

def route_after_decision(state: CyberSecurityAnalysis) -> str:
    if state.is_high_risk:
        return "high"
    else:
        return "standard"

# node to curate a standard security report for low risk system
def standard_security_report(state: CyberSecurityAnalysis) -> dict:
    log.info(f"Curating standard security report")
    response = llm.invoke(
        f"""
            You are an expert cyber security analyser. "
            For the system with this given description: '{state.system_description}', "
            Here are a few cuber security related assessment points curated by specialists - "
            [SYSTEM VULNERABILITIES] : {state.vulnerabilities} \n"
            [DATA EXPOSURE ASSESSMENT] : {state.data_exposure_assessment} \n"
            [RECOMMENDED SAFEGUARDS] : {state.safeguards} \n"
            Now based on the given system and the above specialist points, generate a standard security report which combines the best elements from all and generate a report stating the Vulnerabilities along with their recommended safeguards.
            Format it in a point by point manner.
        """
    )

    return {
        "final_report": f"Standard Risk Report: \n{response.content}",
        "messages": [f"[standard_security_report] Report generated"]
    }

# node to curate a high risk security report for high risk system
def high_risk_security_report(state: CyberSecurityAnalysis) -> dict:
    log.info(f"Curating a high risk security report")
    response = llm.invoke(
        f"""
            You are an expert cyber security analyser. "
            For the system with this given description: '{state.system_description}', "
            Here are a few cuber security related assessment points curated by specialists - "
            [SYSTEM VULNERABILITIES] : {state.vulnerabilities} \n"
            [DATA EXPOSURE ASSESSMENT] : {state.data_exposure_assessment} \n"
            [RECOMMENDED SAFEGUARDS] : {state.safeguards} \n"
            Now based on the given system and the above specialist points, generate a high security report which combines the best elements from all and generate a report stating the Vulnerabilities along with their recommended safeguards.
            Format it in a point by point manner.
        """
    )

    return {
        "final_report": f"High Risk Report: \n{response.content}",
        "messages": [f"[high_risk_security_report] Report generated"]
    }

graph = StateGraph(CyberSecurityAnalysis)

graph.add_node("read_system_info", read_system_info)
graph.add_node("identify_vulnerabilities", identify_vulnerabilities)
graph.add_node("assess_data_exposure", assess_data_exposure)
graph.add_node("recommend_safeguards", recommend_safeguards)
graph.add_node("evaluate_risk_level", evaluate_risk_level)
graph.add_node("standard_security_report", standard_security_report)
graph.add_node("high_risk_security_report", high_risk_security_report)

graph.add_edge(START, "read_system_info")

graph.add_edge("read_system_info", "identify_vulnerabilities")
graph.add_edge("read_system_info", "assess_data_exposure")
graph.add_edge("read_system_info", "recommend_safeguards")

graph.add_edge("identify_vulnerabilities", "evaluate_risk_level")
graph.add_edge("assess_data_exposure", "evaluate_risk_level")
graph.add_edge("recommend_safeguards", "evaluate_risk_level")

graph.add_conditional_edges(
    "evaluate_risk_level",
    route_after_decision,
    {
        "high": "high_risk_security_report",
        "standard": "standard_security_report",
    }
)

graph.add_edge("standard_security_report", END)
graph.add_edge("high_risk_security_report", END)

agent = graph.compile()


def run_cybersecurity_analysis(system_description: str):
    print("=" * 55)
    print(f"  Cyber Security Analysis Report for system: {system_description}")
    print("=" * 55)

    result = agent.invoke({
        "system_description": system_description,
        "messages": [],
    })

    print("\n" + "=" * 55)
    print("  YOUR VULNERABILITIES REPORT")
    print("=" * 55)
    print(f"\n{result['final_report']}")

    print("\n" + "-" * 55)
    print("  MESSAGE LOG")
    print("-" * 55)
    for msg in result["messages"]:
        print(f"  {msg}")

    return result


if __name__ == "__main__":
    print("\n" + "=" * 55)
    print("  Cyber Security Risk Assessment")
    print("=" * 55)
    print("\n  Describe an app or a system and based on the description, the agent ")
    print("  generates a personalised risk assessment report for you.")
    print("  Type 'quit' to exit.\n")

    while True:
        system_description = input("  System Description > ").strip()

        if system_description.lower() in ("quit", "exit", "q"):
            print("\n  Agent shutting down!\n")
            break

        if not system_description:
            continue

        run_cybersecurity_analysis(system_description)
        print("\n")
