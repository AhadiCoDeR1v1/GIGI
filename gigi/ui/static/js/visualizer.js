/**
 * Project GIGI: Real-time Audio / Neural Frequency Waveform Visualizer
 */

class AudioVisualizer {
  constructor(canvasId) {
    this.canvas = document.getElementById(canvasId);
    if (!this.canvas) return;
    this.ctx = this.canvas.getContext('2d');
    this.numBars = 32;
    this.isActive = false;
    this.phase = 0;

    this.canvas.width = 300;
    this.canvas.height = 40;

    this.animate = this.animate.bind(this);
    requestAnimationFrame(this.animate);
  }

  setActive(active) {
    this.isActive = active;
  }

  animate() {
    const ctx = this.ctx;
    ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);

    this.phase += 0.08;
    const barWidth = this.canvas.width / this.numBars;

    for (let i = 0; i < this.numBars; i++) {
      let height = 3;
      if (this.isActive) {
        // Dynamic waveform animation
        height = 6 + Math.abs(Math.sin(this.phase + i * 0.3) * Math.cos(this.phase * 0.5 + i * 0.2)) * 28;
      } else {
        // Idle gentle pulse
        height = 3 + Math.abs(Math.sin(this.phase * 0.5 + i * 0.2)) * 4;
      }

      const x = i * barWidth;
      const y = (this.canvas.height - height) / 2;

      ctx.fillStyle = this.isActive ? '#00f0ff' : 'rgba(0, 240, 255, 0.3)';
      ctx.fillRect(x + 1, y, barWidth - 2, height);
    }

    requestAnimationFrame(this.animate);
  }
}

window.AudioVisualizer = AudioVisualizer;
