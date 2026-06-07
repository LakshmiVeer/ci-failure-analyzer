# CI/CD Failure Analyzer — LLM Powered

An AI-powered tool that analyzes CI/CD pipeline failure logs and identifies root causes using Claude (Anthropic LLM). Built for Kubernetes, Azure DevOps, GitLab CI, and Databricks environments.

## What it does
- Paste any CI/CD failure log → get instant root cause analysis
- Classifies failures: TEST_FLAKINESS, INFRASTRUCTURE, CODE_BUG, CONFIG_ERROR, DEPENDENCY_FAILURE, TIMEOUT
- Provides severity rating and step-by-step action plan
- Supports batch analysis of multiple logs via API

## Tech Stack
- Python 3.11
- Anthropic Claude API (claude-sonnet)
- Flask (web interface)
- Deployed locally or on Azure App Service

## Setup

```bash
# Clone and install
git clone https://github.com/yourusername/ci-failure-analyzer
cd ci-failure-analyzer
python -m venv venv
venv\Scripts\activate  # Windows
pip install anthropic flask python-dotenv

# Add your API key
echo "ANTHROPIC_API_KEY=your_key_here" > .env

# Run
python app.py
# Open http://localhost:5000
```

## API Usage

```bash
# Single log analysis
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{"log_text": "your log here", "context": "GitLab CI - Production"}'

# Batch analysis
curl -X POST http://localhost:5000/batch \
  -H "Content-Type: application/json" \
  -d '{"logs": [{"log_text": "log1", "context": "ctx1"}, {"log_text": "log2"}]}'
```

## Sample Output
```json
{
  "root_cause": "Docker image pull failed due to missing ACR authentication credentials in AKS service account",
  "category": "CONFIG_ERROR",
  "severity": "HIGH",
  "evidence": ["unexpected status code 401 Unauthorized", "Failed to pull image: edpregistry.azurecr.io"],
  "action_plan": [
    "Attach ACR pull role to AKS managed identity: az aks update --attach-acr",
    "Verify imagePullSecrets in deployment manifest",
    "Re-run pipeline after credential update"
  ],
  "estimated_fix_time": "30 minutes",
  "similar_patterns": "Common in AKS deployments after ACR access policy changes"
}
```

## Author
Lakshmi Supriya Veeragandham