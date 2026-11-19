// PlantCare Web Audio Botanical Synthesizer
class BotanicalSoundSystem {
  constructor() {
    this.ctx = null;
    this.soundMap = {
      'chime': this.playChime.bind(this),
      'bell': this.playForestBell.bind(this),
      'breeze': this.playMorningBreeze.bind(this)
    };
  }

  initContext() {
    if (!this.ctx) {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if (AudioContext) {
        this.ctx = new AudioContext();
      }
    }
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
  }

  play(soundName = 'chime') {
    this.initContext();
    if (!this.ctx) return;
    const playFn = this.soundMap[soundName] || this.soundMap['chime'];
    try {
      playFn();
    } catch (e) {
      console.warn("Audio playback failed:", e);
    }
  }

  // Gentle Botanical Chime (F5 -> A5 -> C6 pentatonic chime)
  playChime() {
    const now = this.ctx.currentTime;
    const notes = [698.46, 880.00, 1046.50]; // F5, A5, C6
    notes.forEach((freq, index) => {
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now + index * 0.12);
      
      gain.gain.setValueAtTime(0, now + index * 0.12);
      gain.gain.linearRampToValueAtTime(0.2, now + index * 0.12 + 0.04);
      gain.gain.exponentialRampToValueAtTime(0.001, now + index * 0.12 + 0.9);
      
      osc.connect(gain);
      gain.connect(this.ctx.destination);
      
      osc.start(now + index * 0.12);
      osc.stop(now + index * 0.12 + 1.0);
    });
  }

  // Forest Bell (Deep resonant bell tone)
  playForestBell() {
    const now = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    osc.type = 'triangle';
    osc.frequency.setValueAtTime(440, now); // A4
    osc.frequency.exponentialRampToValueAtTime(220, now + 1.2);

    gain.gain.setValueAtTime(0.3, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 1.2);

    osc.connect(gain);
    gain.connect(this.ctx.destination);

    osc.start(now);
    osc.stop(now + 1.3);
  }

  // Morning Breeze (Harmonic sweep)
  playMorningBreeze() {
    const now = this.ctx.currentTime;
    const osc1 = this.ctx.createOscillator();
    const osc2 = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    osc1.type = 'sine';
    osc2.type = 'sine';

    osc1.frequency.setValueAtTime(523.25, now); // C5
    osc1.frequency.linearRampToValueAtTime(783.99, now + 0.6); // G5

    osc2.frequency.setValueAtTime(659.25, now); // E5
    osc2.frequency.linearRampToValueAtTime(1046.50, now + 0.6); // C6

    gain.gain.setValueAtTime(0, now);
    gain.gain.linearRampToValueAtTime(0.18, now + 0.15);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.9);

    osc1.connect(gain);
    osc2.connect(gain);
    gain.connect(this.ctx.destination);

    osc1.start(now);
    osc2.start(now);
    osc1.stop(now + 1.0);
    osc2.stop(now + 1.0);
  }
}

window.botanicalAudio = new BotanicalSoundSystem();
