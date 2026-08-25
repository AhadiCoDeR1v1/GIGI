/**
 * Project GIGI: Animated Arc Reactor Core Engine
 * Renders rotating holographic concentric rings, reactor nodes, and energy pulse.
 */

class ArcReactor {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext('2d');
    this.angle1 = 0;
    this.angle2 = 0;
    this.pulse = 0;
    this.state = 'idle'; // 'idle', 'analyzing', 'executing', 'blocked'
    
    // Set actual canvas resolution for high-DPI displays
    this.canvas.width = 160;
    this.canvas.height = 160;
    this.cx = 80;
    this.cy = 80;

    this.animate = this.animate.bind(this);
    requestAnimationFrame(this.animate);
  }

  setState(newState) {
    this.state = newState;
    const badge = document.getElementById('coreStateBadge');
    if (badge) {
      badge.textContent = `CORE: ${newState.toUpperCase()}`;
      if (newState === 'blocked') {
        badge.style.color = '#ef4444';
        badge.style.borderColor = '#ef4444';
      } else if (newState === 'executing') {
        badge.style.color = '#10b981';
        badge.style.borderColor = '#10b981';
      } else {
        badge.style.color = '#00f0ff';
        badge.style.borderColor = 'rgba(0, 240, 255, 0.4)';
      }
    }
  }

  animate() {
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

    // Speed up rotations when active
    const speedMult = (this.state === 'analyzing' || this.state === 'executing') ? 2.5 : 1.0;
    this.angle1 += 0.015 * speedMult;
    this.angle2 -= 0.02 * speedMult;
    this.pulse += 0.05 * speedMult;

    const pulseScale = 1 + Math.sin(this.pulse) * 0.08;

    let primaryColor = '#00f0ff';
    let glowColor = 'rgba(0, 240, 255, 0.5)';
    if (this.state === 'blocked') {
      primaryColor = '#ef4444';
      glowColor = 'rgba(239, 68, 68, 0.6)';
    } else if (this.state === 'executing') {
      primaryColor = '#10b981';
      glowColor = 'rgba(16, 185, 129, 0.6)';
    }

    // 1. Outer Glow Ring
    ctx.save();
    ctx.beginPath();
    ctx.arc(this.cx, this.cy, 60 * pulseScale, 0, Math.PI * 2);
    ctx.strokeStyle = glowColor;
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.restore();

    // 2. Outer Rotating Segment Ring
    ctx.save();
    ctx.translate(this.cx, this.cy);
    ctx.rotate(this.angle1);
    ctx.strokeStyle = primaryColor;
    ctx.lineWidth = 2.5;
    ctx.setLineDash([12, 10, 4, 8]);
    ctx.beginPath();
    ctx.arc(0, 0, 52, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();

    // 3. Middle Counter-Rotating Ticks Ring
    ctx.save();
    ctx.translate(this.cx, this.cy);
    ctx.rotate(this.angle2);
    ctx.strokeStyle = primaryColor;
    ctx.lineWidth = 1.5;
    const numTicks = 12;
    for (let i = 0; i < numTicks; i++) {
      ctx.rotate((Math.PI * 2) / numTicks);
      ctx.beginPath();
      ctx.moveTo(38, 0);
      ctx.lineTo(46, 0);
      ctx.stroke();
    }
    ctx.restore();

    // 4. Inner Ring with Nodes
    ctx.save();
    ctx.beginPath();
    ctx.arc(this.cx, this.cy, 30, 0, Math.PI * 2);
    ctx.strokeStyle = primaryColor;
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.restore();

    // 5. Arc Reactor Center Core (Glowing Circle)
    ctx.save();
    ctx.beginPath();
    ctx.arc(this.cx, this.cy, 18 * pulseScale, 0, Math.PI * 2);
    const grad = ctx.createRadialGradient(this.cx, this.cy, 2, this.cx, this.cy, 22);
    grad.addColorStop(0, '#ffffff');
    grad.addColorStop(0.4, primaryColor);
    grad.addColorStop(1, 'transparent');
    ctx.fillStyle = grad;
    ctx.fill();
    ctx.restore();

    requestAnimationFrame(this.animate);
  }
}

window.ArcReactor = ArcReactor;
