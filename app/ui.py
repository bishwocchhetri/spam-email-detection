"""Embedded single-page HTML UI for the spam detector web app."""

INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Spam Email Detector</title>
  <style>
    :root {
      --bg: #0f172a;
      --panel: rgba(30, 41, 59, 0.85);
      --panel-border: rgba(148, 163, 184, 0.16);
      --text: #f1f5f9;
      --muted: #94a3b8;
      --accent: #6366f1;
      --accent-hover: #4f46e5;
      --spam: #ef4444;
      --spam-bg: rgba(239, 68, 68, 0.12);
      --ham: #10b981;
      --ham-bg: rgba(16, 185, 129, 0.12);
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at 20% 10%, #1e1b4b 0%, var(--bg) 55%);
      color: var(--text);
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      align-items: center;
      padding: 40px 16px;
    }
    .container { width: 100%; max-width: 780px; }
    header { text-align: center; margin-bottom: 28px; }
    .badge-pill {
      display: inline-block;
      font-size: 0.75rem;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #c7d2fe;
      background: rgba(99, 102, 241, 0.15);
      border: 1px solid rgba(99, 102, 241, 0.35);
      padding: 5px 12px;
      border-radius: 999px;
      margin-bottom: 14px;
    }
    h1 { font-size: 2.2rem; font-weight: 700; letter-spacing: -0.02em; }
    .subtitle { color: var(--muted); margin-top: 10px; font-size: 1rem; }
    .card {
      background: var(--panel);
      border: 1px solid var(--panel-border);
      border-radius: 18px;
      padding: 26px;
      backdrop-filter: blur(12px);
      box-shadow: 0 20px 45px rgba(0, 0, 0, 0.28);
      margin-bottom: 22px;
    }
    label {
      display: block;
      font-size: 0.88rem;
      font-weight: 600;
      color: #cbd5e1;
      margin-bottom: 8px;
    }
    input, textarea {
      width: 100%;
      background: rgba(15, 23, 42, 0.7);
      border: 1px solid rgba(148, 163, 184, 0.25);
      color: var(--text);
      border-radius: 10px;
      padding: 12px 14px;
      font-size: 0.96rem;
      font-family: inherit;
      outline: none;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }
    input:focus, textarea:focus {
      border-color: var(--accent);
      box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2);
    }
    textarea { min-height: 170px; resize: vertical; line-height: 1.55; }
    .field { margin-bottom: 18px; }
    .examples { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 18px; }
    .chip-btn {
      background: rgba(148, 163, 184, 0.1);
      color: #cbd5e1;
      border: 1px solid rgba(148, 163, 184, 0.2);
      padding: 6px 12px;
      font-size: 0.8rem;
      border-radius: 999px;
      cursor: pointer;
      transition: background 0.15s ease;
    }
    .chip-btn:hover { background: rgba(99, 102, 241, 0.22); color: #fff; }
    .actions { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
    .primary-btn {
      background: var(--accent);
      color: white;
      border: none;
      border-radius: 10px;
      padding: 12px 26px;
      font-size: 0.98rem;
      font-weight: 600;
      cursor: pointer;
      transition: background 0.15s ease;
    }
    .primary-btn:hover:not(:disabled) { background: var(--accent-hover); }
    .primary-btn:disabled { opacity: 0.6; cursor: not-allowed; }
    .clear-btn {
      background: transparent;
      color: var(--muted);
      border: 1px solid rgba(148, 163, 184, 0.25);
      border-radius: 10px;
      padding: 11px 16px;
      font-size: 0.88rem;
      cursor: pointer;
    }
    .clear-btn:hover { color: var(--text); background: rgba(148, 163, 184, 0.08); }
    #result-card { display: none; }
    .result-header { display: flex; align-items: center; justify-content: space-between; gap: 16px; flex-wrap: wrap; }
    .verdict { font-size: 1.5rem; font-weight: 700; display: flex; align-items: center; gap: 10px; }
    .verdict.spam { color: var(--spam); }
    .verdict.ham { color: var(--ham); }
    .pill {
      font-size: 0.85rem;
      font-weight: 600;
      padding: 6px 14px;
      border-radius: 999px;
    }
    .pill.spam { background: var(--spam-bg); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.35); }
    .pill.ham { background: var(--ham-bg); color: #6ee7b7; border: 1px solid rgba(16, 185, 129, 0.35); }
    .bar-track {
      height: 12px;
      background: rgba(148, 163, 184, 0.15);
      border-radius: 999px;
      overflow: hidden;
      margin: 18px 0 8px;
    }
    .bar-fill { height: 100%; border-radius: 999px; transition: width 0.4s ease; }
    .bar-labels { display: flex; justify-content: space-between; color: var(--muted); font-size: 0.82rem; }
    .signals-title { font-size: 0.88rem; font-weight: 600; color: #cbd5e1; margin: 20px 0 10px; }
    .signals { display: flex; flex-wrap: wrap; gap: 8px; }
    .signal-tag {
      background: rgba(99, 102, 241, 0.14);
      border: 1px solid rgba(99, 102, 241, 0.3);
      color: #e0e7ff;
      padding: 5px 11px;
      border-radius: 8px;
      font-size: 0.82rem;
    }
    .error { color: #fca5a5; margin-top: 12px; font-size: 0.9rem; display: none; }
    .metrics-bar {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
      gap: 12px;
      margin-bottom: 22px;
    }
    .metric-box {
      background: rgba(30, 41, 59, 0.6);
      border: 1px solid var(--panel-border);
      border-radius: 12px;
      padding: 14px;
      text-align: center;
    }
    .metric-value { font-size: 1.35rem; font-weight: 700; color: #e0e7ff; }
    .metric-label { font-size: 0.76rem; color: var(--muted); margin-top: 4px; text-transform: uppercase; letter-spacing: 0.05em; }
    footer { text-align: center; color: var(--muted); font-size: 0.84rem; margin-top: 12px; }
    footer a { color: #a5b4fc; text-decoration: none; margin: 0 6px; }
    footer a:hover { text-decoration: underline; }
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div class="badge-pill">Machine Learning · FastAPI</div>
      <h1>Spam Email Detector</h1>
      <p class="subtitle">Paste an email or message below to check whether it's spam or legitimate.</p>
    </header>

    <div class="metrics-bar" id="metrics-bar" style="display:none;">
      <div class="metric-box"><div class="metric-value" id="m-acc">-</div><div class="metric-label">Accuracy</div></div>
      <div class="metric-box"><div class="metric-value" id="m-f1">-</div><div class="metric-label">F1 Score</div></div>
      <div class="metric-box"><div class="metric-value" id="m-auc">-</div><div class="metric-label">ROC-AUC</div></div>
      <div class="metric-box"><div class="metric-value" id="m-n">-</div><div class="metric-label">Training Samples</div></div>
    </div>

    <div class="card">
      <div class="examples">
        <span style="color:var(--muted);font-size:0.8rem;align-self:center;margin-right:4px;">Try an example:</span>
        <button type="button" class="chip-btn" onclick="loadExample('phishing')">Phishing email</button>
        <button type="button" class="chip-btn" onclick="loadExample('lottery')">Lottery scam</button>
        <button type="button" class="chip-btn" onclick="loadExample('crypto')">Crypto scheme</button>
        <button type="button" class="chip-btn" onclick="loadExample('work')">Team update</button>
        <button type="button" class="chip-btn" onclick="loadExample('order')">Order receipt</button>
      </div>
      <form id="predict-form">
        <div class="field">
          <label for="subject">Subject (optional)</label>
          <input id="subject" type="text" maxlength="500" placeholder="e.g. Urgent: verify your account" />
        </div>
        <div class="field">
          <label for="text">Email or message body</label>
          <textarea id="text" placeholder="Paste the full message text here..." required></textarea>
        </div>
        <div class="actions">
          <button type="submit" class="primary-btn" id="submit-btn">Analyze message</button>
          <button type="button" class="clear-btn" onclick="clearForm()">Clear</button>
        </div>
      </form>
      <p class="error" id="error-msg"></p>
    </div>

    <div class="card" id="result-card">
      <div class="result-header">
        <div class="verdict" id="verdict-text">-</div>
        <span class="pill" id="verdict-pill">-</span>
      </div>
      <div class="bar-track"><div class="bar-fill" id="prob-bar"></div></div>
      <div class="bar-labels">
        <span>Spam probability: <strong id="prob-pct">-</strong></span>
        <span>Confidence: <strong id="conf-pct">-</strong></span>
      </div>
      <div id="signals-section">
        <div class="signals-title">Key signals influencing this prediction</div>
        <div class="signals" id="signals-list"></div>
      </div>
    </div>

    <footer>
      <a href="/docs" target="_blank">Interactive API Docs</a> ·
      <a href="/health" target="_blank">Health Check</a> ·
      <a href="/model/info" target="_blank">Model Info</a>
    </footer>
  </div>

  <script>
    const EXAMPLES = {
      phishing: {
        subject: 'Urgent: Your account has been suspended',
        text: 'Dear valued customer, we detected unusual sign-in activity on your bank account. You must verify your identity and confirm your password immediately at http://secure-login-verify.example.com within 24 hours or your account will be permanently closed.'
      },
      lottery: {
        subject: 'CONGRATULATIONS! You won $1,500,000',
        text: 'Dear winner, your email address was selected in our international sweepstakes draw! You have won $1,500,000 USD. To claim your cash prize immediately, send your full name, address, and bank account details to winner-claim@lottery-prize.example.net today!'
      },
      crypto: {
        subject: 'Exclusive Bitcoin investment - guaranteed 500% profit',
        text: 'Dear friend, invest $500 in our automated crypto trading system and earn $25,000 in 7 days! Guaranteed returns, zero risk. Double your Bitcoin in 24 hours at https://crypto-profit-now.example.biz'
      },
      work: {
        subject: 'Project sync notes and Friday review',
        text: 'Hi team, thanks for the productive meeting today. Here is a quick recap of the action items: Sarah will update the API documentation by Thursday, and David will review the pull request for the user dashboard. Let us meet on Friday at 10 AM to go over the release checklist. Best, Michael'
      },
      order: {
        subject: 'Your order #58210 has been shipped',
        text: 'Hello, good news! Your order of wireless headphones and USB-C charging cable has been shipped. Estimated delivery is Friday, April 17. You can view your tracking number and invoice in your account order history. Thank you for shopping with us.'
      }
    };

    function loadExample(key) {
      const ex = EXAMPLES[key];
      document.getElementById('subject').value = ex.subject;
      document.getElementById('text').value = ex.text;
      hideError();
    }

    function clearForm() {
      document.getElementById('subject').value = '';
      document.getElementById('text').value = '';
      document.getElementById('result-card').style.display = 'none';
      hideError();
    }

    function showError(msg) {
      const el = document.getElementById('error-msg');
      el.textContent = msg;
      el.style.display = 'block';
    }

    function hideError() {
      const el = document.getElementById('error-msg');
      el.style.display = 'none';
    }

    document.getElementById('predict-form').addEventListener('submit', async (e) => {
      e.preventDefault();
      hideError();
      const btn = document.getElementById('submit-btn');
      btn.disabled = true;
      btn.textContent = 'Analyzing...';

      try {
        const res = await fetch('/predict', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            subject: document.getElementById('subject').value || null,
            text: document.getElementById('text').value
          })
        });
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          throw new Error(typeof err.detail === 'string' ? err.detail : 'Invalid input or server error.');
        }
        const data = await res.json();
        renderResult(data);
      } catch (err) {
        showError(err.message || 'Something went wrong. Please try again.');
      } finally {
        btn.disabled = false;
        btn.textContent = 'Analyze message';
      }
    });

    function renderResult(data) {
      const card = document.getElementById('result-card');
      card.style.display = 'block';
      const verdict = document.getElementById('verdict-text');
      const pill = document.getElementById('verdict-pill');
      const bar = document.getElementById('prob-bar');

      if (data.is_spam) {
        verdict.textContent = 'Spam message';
        verdict.className = 'verdict spam';
        pill.textContent = 'SPAM';
        pill.className = 'pill spam';
        bar.style.background = 'linear-gradient(90deg, #f59e0b, #ef4444)';
      } else {
        verdict.textContent = 'Legitimate (Ham)';
        verdict.className = 'verdict ham';
        pill.textContent = 'SAFE';
        pill.className = 'pill ham';
        bar.style.background = 'linear-gradient(90deg, #34d399, #10b981)';
      }

      const probPct = (data.spam_probability * 100).toFixed(1);
      bar.style.width = Math.max(probPct, 2) + '%';
      document.getElementById('prob-pct').textContent = probPct + '%';
      document.getElementById('conf-pct').textContent = (data.confidence * 100).toFixed(1) + '%';

      const list = document.getElementById('signals-list');
      list.innerHTML = '';
      const section = document.getElementById('signals-section');
      if (data.signals && data.signals.length) {
        section.style.display = 'block';
        data.signals.forEach(s => {
          const span = document.createElement('span');
          span.className = 'signal-tag';
          span.textContent = s.feature;
          list.appendChild(span);
        });
      } else {
        section.style.display = 'none';
      }
    }

    async function loadMetrics() {
      try {
        const res = await fetch('/model/info');
        if (!res.ok) return;
        const info = await res.json();
        if (info.metrics) {
          document.getElementById('metrics-bar').style.display = 'grid';
          document.getElementById('m-acc').textContent = (info.metrics.accuracy * 100).toFixed(2) + '%';
          document.getElementById('m-f1').textContent = (info.metrics.f1_score * 100).toFixed(2) + '%';
          document.getElementById('m-auc').textContent = info.metrics.roc_auc.toFixed(4);
          document.getElementById('m-n').textContent = info.metrics.dataset_size.toLocaleString();
        }
      } catch (_) { /* metrics bar is optional */ }
    }
    loadMetrics();
  </script>
</body>
</html>
"""
