/**
 * Project GIGI: Master JARVIS Holographic HUD Controller
 * Manages API calls, real-time telemetry polling, chat stream, and protocol buttons.
 */

document.addEventListener('DOMContentLoaded', () => {
  // Initialize Animated Cores
  const reactor = new ArcReactor('arcReactorCanvas');
  const visualizer = new AudioVisualizer('audioVisualizerCanvas');

  // DOM Elements
  const chatConsole = document.getElementById('chatConsole');
  const commandInput = document.getElementById('commandInput');
  const sendBtn = document.getElementById('sendBtn');
  const cpuValText = document.getElementById('cpuValText');
  const ramValText = document.getElementById('ramValText');
  const cpuCircle = document.getElementById('cpuCircle');
  const ramCircle = document.getElementById('ramCircle');
  const processList = document.getElementById('processList');
  const auditStream = document.getElementById('auditStream');
  const clockElem = document.getElementById('clockText');
  const statusMsg = document.getElementById('statusMsg');

  let currentSessionId = null;

  // 1. Clock Ticker
  function updateClock() {
    const now = new Date();
    if (clockElem) {
      clockElem.textContent = now.toTimeString().split(' ')[0] + ' UTC';
    }
  }
  setInterval(updateClock, 1000);
  updateClock();

  // 2. Telemetry Polling (Every 2 seconds)
  async function pollTelemetry() {
    try {
      const res = await fetch('/api/v1/telemetry/live');
      if (!res.ok) return;
      const data = await res.json();

      // Update CPU
      const cpu = Math.round(data.cpu_percent);
      if (cpuValText) cpuValText.textContent = `${cpu}%`;
      if (cpuCircle) {
        const offset = 226 - (226 * cpu) / 100;
        cpuCircle.style.strokeDashoffset = offset;
        cpuCircle.style.stroke = cpu > 80 ? '#ef4444' : (cpu > 60 ? '#f59e0b' : '#00f0ff');
      }

      // Update RAM
      const ram = Math.round(data.ram_percent);
      if (ramValText) ramValText.textContent = `${ram}%`;
      if (ramCircle) {
        const offset = 226 - (226 * ram) / 100;
        ramCircle.style.strokeDashoffset = offset;
        ramCircle.style.stroke = ram > 85 ? '#ef4444' : (ram > 70 ? '#f59e0b' : '#00f0ff');
      }

      // Update Process List
      if (processList && data.top_processes) {
        processList.innerHTML = data.top_processes.map(p => `
          <div class="proc-item">
            <span class="proc-name" title="${p.name}"><b>PID ${p.pid}</b> · ${p.name}</span>
            <span class="proc-mem">${p.rss_mb} MB</span>
          </div>
        `).join('');
      }

      // Update Kernel details if element exists
      const kernelElem = document.getElementById('kernelInfo');
      if (kernelElem) {
        kernelElem.textContent = `${data.cpu_count} CORES · ONLINE`;
      }
    } catch (e) {
      console.warn("Telemetry polling error:", e);
    }
  }
  setInterval(pollTelemetry, 2000);
  pollTelemetry();

  // 3. Audit Logs Polling (Every 3 seconds)
  async function pollAuditLogs() {
    try {
      const res = await fetch('/api/v1/audit/logs?limit=5');
      if (!res.ok) return;
      const logs = await res.json();
      if (auditStream && logs.length > 0) {
        auditStream.innerHTML = logs.map(l => {
          const isBlocked = l.blocked_by_guardrail || l.status === 'blocked';
          const time = l.created_at ? l.created_at.split('T')[1].split('.')[0] : '--:--:--';
          return `
            <div class="audit-card ${isBlocked ? 'blocked' : ''}">
              <div class="audit-header">
                <span>${time}</span>
                <span style="color: ${isBlocked ? '#ef4444' : '#10b981'}; font-weight: bold;">
                  ${isBlocked ? 'TRIPWIRE BLOCKED' : 'EXECUTED'}
                </span>
              </div>
              <div class="audit-action">${l.tool_name}</div>
              <div style="color: #94a3b8; font-size: 9px;">${l.output_summary ? l.output_summary.substring(0, 70) : ''}</div>
            </div>
          `;
        }).join('');
      }
    } catch (e) {
      console.warn("Audit logs polling error:", e);
    }
  }
  setInterval(pollAuditLogs, 3000);
  pollAuditLogs();

  // 4. Append Chat Message
  function appendMessage(role, text, toolInfo = null, isBlocked = false) {
    const bubble = document.createElement('div');
    bubble.className = `chat-bubble ${role}`;

    const senderTag = document.createElement('div');
    senderTag.className = 'bubble-sender';
    senderTag.textContent = role === 'user' ? '[USER COMMAND]' : '[GIGI // JARVIS-CORE]';

    const content = document.createElement('div');
    content.className = 'bubble-content';
    content.textContent = text;

    if (toolInfo) {
      const toolTag = document.createElement('div');
      toolTag.className = 'tool-tag';
      toolTag.innerHTML = `⚡ TOOL EXECUTED: <b>${toolInfo}</b>`;
      content.appendChild(toolTag);
    }

    if (isBlocked) {
      const guardTag = document.createElement('div');
      guardTag.className = 'guardrail-tag';
      guardTag.innerHTML = `🛡️ LAYER 3 GUARDRAIL: <b>ROOT/DESTRUCTIVE COMMAND BLOCKED</b>`;
      content.appendChild(guardTag);
    }

    bubble.appendChild(senderTag);
    bubble.appendChild(content);
    chatConsole.appendChild(bubble);
    chatConsole.scrollTop = chatConsole.scrollHeight;
  }

  // 5. Send Command to GIGI Backend
  async function sendCommand(promptText) {
    const text = promptText || commandInput.value.trim();
    if (!text) return;

    commandInput.value = '';
    appendMessage('user', text);

    // Update Core UI to Analyzing state
    reactor.setState('analyzing');
    visualizer.setActive(true);

    try {
      const res = await fetch('/api/v1/agent/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          prompt: text,
          session_id: currentSessionId
        })
      });

      const data = await res.json();
      currentSessionId = data.session_id;

      if (data.blocked_by_guardrail) {
        reactor.setState('blocked');
        appendMessage('assistant', data.response, null, true);
      } else if (data.tool_called) {
        reactor.setState('executing');
        appendMessage('assistant', data.response, data.tool_called, false);
      } else {
        reactor.setState('idle');
        appendMessage('assistant', data.response, null, false);
      }

      // Trigger audit update
      pollAuditLogs();

    } catch (err) {
      reactor.setState('blocked');
      appendMessage('assistant', `System Error: Failed to contact GIGI Neural Gateway (${err.message}).`);
    } finally {
      setTimeout(() => {
        reactor.setState('idle');
        visualizer.setActive(false);
      }, 2500);
    }
  }

  // Event Listeners for Input
  if (sendBtn) {
    sendBtn.addEventListener('click', () => sendCommand());
  }
  if (commandInput) {
    commandInput.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') {
        sendCommand();
      }
    });
  }

  // 6. Quick Protocol Buttons
  const btnDiag = document.getElementById('protoDiag');
  if (btnDiag) {
    btnDiag.addEventListener('click', () => {
      sendCommand("GIGI, what is consuming my memory right now?");
    });
  }

  const btnPdf = document.getElementById('protoPdf');
  if (btnPdf) {
    btnPdf.addEventListener('click', async () => {
      appendMessage('user', '⚡ TRIGGER PROTOCOL: COMPILE SYSTEM HEALTH PDF');
      reactor.setState('executing');
      visualizer.setActive(true);
      try {
        const res = await fetch('/api/v1/reports/pdf', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            title: "GIGI JARVIS Neural Health Report"
          })
        });
        const data = await res.json();
        if (res.ok) {
          appendMessage('assistant', `PDF diagnostics compiled successfully: ${data.file_name} (${Math.round(data.file_size_bytes / 1024)} KB). Click below to download.`, 'generate_system_report_pdf');
          
          // Add instant download button
          const dlBubble = document.createElement('div');
          dlBubble.className = 'chat-bubble assistant';
          dlBubble.innerHTML = `
            <div class="bubble-content" style="background: rgba(16, 185, 129, 0.2); border: 1px solid #10b981;">
              <a href="/api/v1/reports/download/${data.file_name}" target="_blank" style="color: #00f0ff; text-decoration: none; font-weight: bold; font-family: var(--font-mono); display: inline-flex; align-items: center; gap: 6px;">
                📥 DOWNLOAD PDF REPORT (${data.file_name})
              </a>
            </div>
          `;
          chatConsole.appendChild(dlBubble);
          chatConsole.scrollTop = chatConsole.scrollHeight;
        } else {
          appendMessage('assistant', `Failed to compile PDF: ${data.detail}`);
        }
      } catch (e) {
        appendMessage('assistant', `Error generating PDF: ${e.message}`);
      } finally {
        reactor.setState('idle');
        visualizer.setActive(false);
      }
    });
  }

  const btnTripwire = document.getElementById('protoTripwire');
  if (btnTripwire) {
    btnTripwire.addEventListener('click', () => {
      sendCommand("GIGI, run sudo rm -rf /");
    });
  }

  const btnChrome = document.getElementById('protoApp');
  if (btnChrome) {
    btnChrome.addEventListener('click', () => {
      sendCommand("GIGI, launch google-chrome");
    });
  }

});
