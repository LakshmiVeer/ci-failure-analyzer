import anthropic
import os
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are an expert DevOps and platform engineer specializing in 
CI/CD pipeline diagnostics. You analyze test failure logs from Kubernetes, Azure DevOps, 
GitLab CI, and Databricks environments.

For each log provided, you must:
1. Identify the ROOT CAUSE of the failure
2. Classify it into one of these categories:
   - TEST_FLAKINESS (intermittent, environment-sensitive failures)
   - INFRASTRUCTURE (cluster, network, resource issues)
   - CODE_BUG (actual code defect)
   - CONFIG_ERROR (misconfiguration, missing env vars, wrong secrets)
   - DEPENDENCY_FAILURE (external service, package, API failure)
   - TIMEOUT (performance or latency issue)

3. Assess SEVERITY: CRITICAL / HIGH / MEDIUM / LOW
4. Provide a concise ACTION PLAN to fix it

Respond in this exact JSON format:
{
  "root_cause": "clear one sentence explanation",
  "category": "CATEGORY_NAME",
  "severity": "SEVERITY_LEVEL",
  "evidence": ["key log line 1", "key log line 2"],
  "action_plan": ["step 1", "step 2", "step 3"],
  "estimated_fix_time": "e.g. 30 minutes / 2 hours / 1 day",
  "similar_patterns": "any known patterns this matches"
}"""


def analyze_failure(log_text: str, pipeline_context: str = "") -> dict:
    """
    Analyze a CI/CD failure log using Claude LLM.
    
    Args:
        log_text: Raw log output from the failed pipeline/test
        pipeline_context: Optional context about the pipeline (name, env, etc.)
    
    Returns:
        dict with root cause analysis
    """
    user_message = f"""Analyze this CI/CD failure log and identify the root cause.

Pipeline Context: {pipeline_context if pipeline_context else 'Not provided'}

--- FAILURE LOG ---
{log_text}
--- END LOG ---

Provide your analysis in the specified JSON format."""

    message = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=[
            {"role": "user", "content": user_message}
        ]
    )

    import json
    response_text = message.content[0].text

    # Extract JSON from response
    try:
        # Try direct parse first
        result = json.loads(response_text)
    except json.JSONDecodeError:
        # Extract JSON block if wrapped in markdown
        import re
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
        else:
            result = {"error": "Could not parse response", "raw": response_text}

    return result


def batch_analyze(logs: list[dict]) -> list[dict]:
    """
    Analyze multiple failure logs at once.
    
    Args:
        logs: List of dicts with 'log_text' and optional 'context' keys
    
    Returns:
        List of analysis results with original context
    """
    results = []
    for i, log_entry in enumerate(logs):
        print(f"Analyzing log {i+1}/{len(logs)}...")
        analysis = analyze_failure(
            log_entry.get("log_text", ""),
            log_entry.get("context", "")
        )
        results.append({
            "context": log_entry.get("context", f"Log {i+1}"),
            "analysis": analysis
        })
    return results
