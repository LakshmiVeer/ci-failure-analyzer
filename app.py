from flask import Flask, render_template_string, request, jsonify
from analyzer import analyze_failure, batch_analyze
from sample_logs import SAMPLE_LOGS

app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>CI/CD Failure Analyzer — LLM Powered</title>
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: 'Segoe UI', sans-serif; background: #0f1117; color: #e0e0e0; }
        .header { background: #1a1d2e; padding: 24px 40px; border-bottom: 1px solid #2d3148; }
        .header h1 { color: #4fc3f7; font-size: 22px; font-weight: 600; }
        .header p { color: #888; font-size: 13px; margin-top: 4px; }
        .container { max-width: 1100px; margin: 0 auto; padding: 32px 40px; }
        .card { background: #1a1d2e; border: 1px solid #2d3148; border-radius: 10px; padding: 24px; margin-bottom: 24px; }
        .card h2 { font-size: 15px; color: #4fc3f7; margin-bottom: 16px; font-weight: 500; }
        textarea { width: 100%; background: #0f1117; border: 1px solid #2d3148; color: #e0e0e0; 
                   border-radius: 6px; padding: 12px; font-family: 'Courier New', monospace; 
                   font-size: 12px; resize: vertical; outline: none; }
        textarea:focus { border-color: #4fc3f7; }
        input[type=text] { width: 100%; background: #0f1117; border: 1px solid #2d3148; 
                           color: #e0e0e0; border-radius: 6px; padding: 10px 12px; 
                           font-size: 13px; outline: none; margin-bottom: 12px; }
        input[type=text]:focus { border-color: #4fc3f7; }
        .btn { background: #4fc3f7; color: #0f1117; border: none; padding: 10px 24px; 
               border-radius: 6px; font-size: 13px; font-weight: 600; cursor: pointer; 
               transition: background 0.2s; }
        .btn:hover { background: #81d4fa; }
        .btn-secondary { background: #2d3148; color: #e0e0e0; margin-left: 10px; }
        .btn-secondary:hover { background: #3d4168; }
        .samples { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
        .sample-btn { background: #2d3148; color: #aaa; border: 1px solid #3d4168; 
                      padding: 5px 12px; border-radius: 4px; font-size: 11px; cursor: pointer; }
        .sample-btn:hover { background: #3d4168; color: #e0e0e0; }
        .result { display: none; }
        .result.show { display: block; }
        .severity-CRITICAL { color: #f44336; font-weight: 700; }
        .severity-HIGH { color: #ff9800; font-weight: 700; }
        .severity-MEDIUM { color: #ffeb3b; font-weight: 600; }
        .severity-LOW { color: #4caf50; font-weight: 600; }
        .category-badge { background: #2d3148; color: #4fc3f7; padding: 3px 10px; 
                          border-radius: 12px; font-size: 11px; font-weight: 600; }
        .root-cause { font-size: 16px; color: #fff; margin: 12px 0; line-height: 1.5; }
        .section-label { color: #888; font-size: 11px; text-transform: uppercase; 
                         letter-spacing: 1px; margin: 16px 0 8px; }
        .evidence { background: #0f1117; border-left: 3px solid #f44336; padding: 8px 12px; 
                    border-radius: 0 4px 4px 0; font-family: monospace; font-size: 12px; 
                    color: #ff8a80; margin: 4px 0; }
        .action-item { display: flex; gap: 10px; align-items: flex-start; margin: 6px 0; }
        .action-num { background: #4fc3f7; color: #0f1117; width: 20px; height: 20px; 
                      border-radius: 50%; display: flex; align-items: center; justify-content: center; 
                      font-size: 11px; font-weight: 700; flex-shrink: 0; margin-top: 1px; }
        .action-text { font-size: 13px; line-height: 1.5; }
        .meta-row { display: flex; gap: 24px; margin-top: 16px; flex-wrap: wrap; }
        .meta-item { font-size: 12px; color: #888; }
        .meta-item span { color: #e0e0e0; }
        .loading { display: none; color: #4fc3f7; font-size: 13px; margin-top: 10px; }
        .loading.show { display: block; }
        .error-msg { color: #f44336; font-size: 13px; margin-top: 10px; display: none; }
        .error-msg.show { display: block; }
        .divider { border: none; border-top: 1px solid #2d3148; margin: 20px 0; }
    </style>
</head>
<body>

<div class="header">
    <h1>⚡ CI/CD Failure Analyzer</h1>
    <p>LLM-powered root cause analysis for pipeline failures • Kubernetes • Azure DevOps • GitLab CI • Databricks</p>
</div>

<div class="container">
    <div class="card">
        <h2>Paste Failure Log</h2>
        
        <p style="font-size:12px; color:#888; margin-bottom:8px;">Load a sample log:</p>
        <div class="samples" id="sampleBtns"></div>
        
        <input type="text" id="contextInput" placeholder="Pipeline context (optional) — e.g. GitLab CI, AKS Prod, Databricks UAT">
        <textarea id="logInput" rows="12" placeholder="Paste your CI/CD failure log here..."></textarea>
        
        <div style="margin-top: 12px; display: flex; align-items: center;">
            <button class="btn" onclick="analyze()">Analyze Failure</button>
            <button class="btn btn-secondary" onclick="clearAll()">Clear</button>
        </div>
        
        <div class="loading" id="loading">⏳ Analyzing with Claude AI...</div>
        <div class="error-msg" id="errorMsg"></div>
    </div>

    <div class="card result" id="resultCard">
        <h2>Root Cause Analysis</h2>
        
        <div style="display: flex; align-items: center; gap: 12px; flex-wrap: wrap;">
            <span class="category-badge" id="category"></span>
            <span id="severity"></span>
        </div>
        
        <div class="root-cause" id="rootCause"></div>
        
        <hr class="divider">
        
        <div class="section-label">Evidence from logs</div>
        <div id="evidence"></div>
        
        <div class="section-label">Action Plan</div>
        <div id="actionPlan"></div>
        
        <div class="meta-row">
            <div class="meta-item">Estimated fix time: <span id="fixTime"></span></div>
            <div class="meta-item">Pattern: <span id="pattern"></span></div>
        </div>
    </div>
</div>

<script>
    const samples = {{ samples|tojson }};
    
    // Build sample buttons
    const container = document.getElementById('sampleBtns');
    samples.forEach((s, i) => {
        const btn = document.createElement('button');
        btn.className = 'sample-btn';
        btn.textContent = s.context.split(' - ')[0] + ' ' + (i+1);
        btn.onclick = () => {
            document.getElementById('logInput').value = s.log_text.trim();
            document.getElementById('contextInput').value = s.context;
        };
        container.appendChild(btn);
    });

    async function analyze() {
        const log = document.getElementById('logInput').value.trim();
        const context = document.getElementById('contextInput').value.trim();
        
        if (!log) {
            showError('Please paste a failure log first.');
            return;
        }
        
        document.getElementById('loading').classList.add('show');
        document.getElementById('resultCard').classList.remove('show');
        document.getElementById('errorMsg').classList.remove('show');
        
        try {
            const response = await fetch('/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ log_text: log, context: context })
            });
            
            const data = await response.json();
            
            if (data.error) {
                showError('Analysis failed: ' + data.error);
                return;
            }
            
            renderResult(data);
        } catch (err) {
            showError('Request failed: ' + err.message);
        } finally {
            document.getElementById('loading').classList.remove('show');
        }
    }

    function renderResult(data) {
        document.getElementById('category').textContent = data.category || 'UNKNOWN';
        
        const sev = data.severity || 'MEDIUM';
        const sevEl = document.getElementById('severity');
        sevEl.textContent = sev;
        sevEl.className = 'severity-' + sev;
        
        document.getElementById('rootCause').textContent = data.root_cause || '';
        
        // Evidence
        const evContainer = document.getElementById('evidence');
        evContainer.innerHTML = '';
        (data.evidence || []).forEach(e => {
            const div = document.createElement('div');
            div.className = 'evidence';
            div.textContent = e;
            evContainer.appendChild(div);
        });
        
        // Action plan
        const apContainer = document.getElementById('actionPlan');
        apContainer.innerHTML = '';
        (data.action_plan || []).forEach((step, i) => {
            apContainer.innerHTML += `
                <div class="action-item">
                    <div class="action-num">${i+1}</div>
                    <div class="action-text">${step}</div>
                </div>`;
        });
        
        document.getElementById('fixTime').textContent = data.estimated_fix_time || 'Unknown';
        document.getElementById('pattern').textContent = data.similar_patterns || 'None identified';
        
        document.getElementById('resultCard').classList.add('show');
        document.getElementById('resultCard').scrollIntoView({ behavior: 'smooth' });
    }

    function showError(msg) {
        const el = document.getElementById('errorMsg');
        el.textContent = msg;
        el.classList.add('show');
        document.getElementById('loading').classList.remove('show');
    }

    function clearAll() {
        document.getElementById('logInput').value = '';
        document.getElementById('contextInput').value = '';
        document.getElementById('resultCard').classList.remove('show');
        document.getElementById('errorMsg').classList.remove('show');
    }
</script>

</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, samples=SAMPLE_LOGS)

@app.route('/analyze', methods=['POST'])
def analyze():
    data = request.get_json()
    log_text = data.get('log_text', '')
    context = data.get('context', '')
    
    if not log_text:
        return jsonify({"error": "No log text provided"})
    
    result = analyze_failure(log_text, context)
    return jsonify(result)

@app.route('/batch', methods=['POST'])
def batch():
    data = request.get_json()
    logs = data.get('logs', [])
    results = batch_analyze(logs)
    return jsonify(results)

@app.route('/health')
def health():
    return jsonify({"status": "ok", "model": "claude-sonnet-4-20250514"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
