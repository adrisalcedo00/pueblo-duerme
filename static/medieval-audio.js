/**
 * Motor de Audio Medieval Procedural (Web Audio API)
 * - Música medieval generativa (Laúd / Arpa trovadoresca en Re Dórico + Bordón de zanfona/órgano)
 *   adaptativa según fase (Taberna/Día vs Noche mística).
 * - Efectos de sonido (SFX):
 *   - Noche: Aullido de lobo lejano + viento nocturno + tambor grave
 *   - Muerte: Campana de hierro de difuntos + golpe fúnebre
 *   - Amanecer: Cuerno medieval de caza
 *   - Disparo del Cazador: Ballesta medieval
 *   - Victoria: Fanfarria de trompetas/laúd medieval
 */
(function () {
  const STORAGE_MUSIC = "pueblo_medieval_music";
  const STORAGE_SFX = "pueblo_medieval_sfx";

  class MedievalAudioEngine {
    constructor(opts = {}) {
      this.ctx = null;
      this.masterGain = null;
      this.musicGain = null;
      this.sfxGain = null;
      this.reverb = null;

      const savedMusic = localStorage.getItem(STORAGE_MUSIC);
      const savedSfx = localStorage.getItem(STORAGE_SFX);
      this.musicEnabled = savedMusic !== null ? savedMusic === "1" : (opts.defaultMusic !== false);
      this.sfxEnabled = savedSfx !== null ? savedSfx === "1" : (opts.defaultSfx !== false);

      this.mood = "lobby"; // lobby | day | night | witch | gameover
      this.isPlayingMusic = false;
      this.seqTimer = null;
      this.droneNodes = null;
      this.step = 0;
      this.unlocked = false;

      this._bindUnlock();
    }

    _bindUnlock() {
      const unlock = () => {
        this.init();
        if (this.ctx && this.ctx.state === "suspended") {
          this.ctx.resume().then(() => {
            this.unlocked = true;
            this._syncMusicState();
            this._notifyUI();
          });
        } else if (this.ctx) {
          this.unlocked = true;
          this._syncMusicState();
          this._notifyUI();
        }
      };
      ["pointerdown", "keydown", "touchstart"].forEach(ev => {
        window.addEventListener(ev, unlock, { once: false, passive: true });
      });
    }

    init() {
      if (this.ctx) return;
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;

      this.ctx = new AudioCtx();
      this.masterGain = this.ctx.createGain();
      this.masterGain.gain.value = 0.85;
      this.masterGain.connect(this.ctx.destination);

      // Reverberación acústica de sala de piedra / iglesia medieval
      this.reverb = this.ctx.createConvolver();
      this.reverb.buffer = this._createStoneHallImpulse(2.4, 2.6);
      const reverbGain = this.ctx.createGain();
      reverbGain.gain.value = 0.42;
      this.reverb.connect(reverbGain);
      reverbGain.connect(this.masterGain);

      this.musicGain = this.ctx.createGain();
      this.musicGain.gain.value = this.musicEnabled ? 0.34 : 0.0;
      this.musicGain.connect(this.masterGain);
      this.musicGain.connect(this.reverb);

      this.sfxGain = this.ctx.createGain();
      this.sfxGain.gain.value = this.sfxEnabled ? 0.72 : 0.0;
      this.sfxGain.connect(this.masterGain);
      this.sfxGain.connect(this.reverb);
    }

    _createStoneHallImpulse(duration, decay) {
      const rate = this.ctx.sampleRate;
      const length = Math.floor(rate * duration);
      const impulse = this.ctx.createBuffer(2, length, rate);
      for (let ch = 0; ch < 2; ch++) {
        const data = impulse.getChannelData(ch);
        for (let i = 0; i < length; i++) {
          const t = i / length;
          data[i] = (Math.random() * 2 - 1) * Math.pow(1 - t, decay) * (i < 400 ? i / 400 : 1);
        }
      }
      return impulse;
    }

    onChange(cb) {
      this._onChange = cb;
    }

    _notifyUI() {
      if (typeof this._onChange === "function") this._onChange();
    }

    toggleMusic() {
      this.init();
      if (this.ctx && this.ctx.state === "suspended") this.ctx.resume();
      this.unlocked = true;
      this.musicEnabled = !this.musicEnabled;
      localStorage.setItem(STORAGE_MUSIC, this.musicEnabled ? "1" : "0");
      if (this.musicGain && this.ctx) {
        this.musicGain.gain.setTargetAtTime(this.musicEnabled ? 0.34 : 0.0, this.ctx.currentTime, 0.12);
      }
      this._syncMusicState();
      this._notifyUI();
    }

    toggleSfx() {
      this.init();
      if (this.ctx && this.ctx.state === "suspended") this.ctx.resume();
      this.unlocked = true;
      this.sfxEnabled = !this.sfxEnabled;
      localStorage.setItem(STORAGE_SFX, this.sfxEnabled ? "1" : "0");
      if (this.sfxGain && this.ctx) {
        this.sfxGain.gain.setTargetAtTime(this.sfxEnabled ? 0.72 : 0.0, this.ctx.currentTime, 0.08);
      }
      if (this.sfxEnabled) this.playSealStamp();
      this._notifyUI();
    }

    setMood(newMood) {
      if (this.mood === newMood) return;
      this.mood = newMood;
      if (this.droneNodes && this.ctx) {
        // Ajustar el filtro del bordón según sea día/taberna o noche oscura
        const cutoff = (newMood === "night" || newMood === "witch") ? 175 : 290;
        this.droneNodes.filter.frequency.setTargetAtTime(cutoff, this.ctx.currentTime, 0.8);
      }
    }

    _syncMusicState() {
      if (!this.ctx) return;
      if (this.musicEnabled && !this.isPlayingMusic && this.ctx.state === "running") {
        this._startMusicLoop();
      } else if (!this.musicEnabled && this.isPlayingMusic) {
        this._stopMusicLoop();
      }
    }

    _startDrone() {
      if (!this.ctx || this.droneNodes) return;
      const now = this.ctx.currentTime;
      // Bordón medieval en Re2 (73.42 Hz) y La2 (110.0 Hz)
      const osc1 = this.ctx.createOscillator();
      const osc2 = this.ctx.createOscillator();
      const lfo = this.ctx.createOscillator();
      const lfoGain = this.ctx.createGain();
      const filter = this.ctx.createBiquadFilter();
      const gain = this.ctx.createGain();

      osc1.type = "sawtooth";
      osc1.frequency.value = 73.42; // D2
      osc2.type = "triangle";
      osc2.frequency.value = 110.0; // A2

      filter.type = "lowpass";
      filter.frequency.value = (this.mood === "night" || this.mood === "witch") ? 175 : 280;
      filter.Q.value = 1.2;

      lfo.type = "sine";
      lfo.frequency.value = 0.14;
      lfoGain.gain.value = 45;
      lfo.connect(lfoGain);
      lfoGain.connect(filter.frequency);

      gain.gain.setValueAtTime(0.001, now);
      gain.gain.exponentialRampToValueAtTime(0.18, now + 1.8);

      osc1.connect(filter);
      osc2.connect(filter);
      filter.connect(gain);
      gain.connect(this.musicGain);

      osc1.start(now);
      osc2.start(now);
      lfo.start(now);

      this.droneNodes = { osc1, osc2, lfo, filter, gain };
    }

    _stopDrone() {
      if (!this.droneNodes || !this.ctx) return;
      const now = this.ctx.currentTime;
      const d = this.droneNodes;
      this.droneNodes = null;
      try {
        d.gain.gain.setTargetAtTime(0.0001, now, 0.25);
        setTimeout(() => {
          try { d.osc1.stop(); d.osc2.stop(); d.lfo.stop(); } catch (_) {}
        }, 900);
      } catch (_) {}
    }

    _pluckLute(freq, duration = 1.4, velocity = 0.35, dark = false) {
      if (!this.ctx || !this.musicEnabled) return;
      const now = this.ctx.currentTime;

      const osc1 = this.ctx.createOscillator();
      const osc2 = this.ctx.createOscillator();
      const filter = this.ctx.createBiquadFilter();
      const env = this.ctx.createGain();

      osc1.type = dark ? "sine" : "triangle";
      osc1.frequency.setValueAtTime(freq, now);

      osc2.type = "sawtooth";
      osc2.frequency.setValueAtTime(freq * 2, now); // octava brillante de cuerda pulsada
      const osc2Gain = this.ctx.createGain();
      osc2Gain.gain.setValueAtTime(dark ? 0.06 : 0.14, now);
      osc2Gain.gain.exponentialRampToValueAtTime(0.001, now + 0.22);

      filter.type = "lowpass";
      filter.frequency.setValueAtTime(dark ? 1100 : 2100, now);
      filter.frequency.exponentialRampToValueAtTime(dark ? 320 : 520, now + duration * 0.75);

      env.gain.setValueAtTime(0.001, now);
      env.gain.linearRampToValueAtTime(velocity, now + 0.016);
      env.gain.exponentialRampToValueAtTime(0.0008, now + duration);

      osc1.connect(filter);
      osc2.connect(osc2Gain);
      osc2Gain.connect(filter);
      filter.connect(env);
      env.connect(this.musicGain);

      osc1.start(now);
      osc2.start(now);
      osc1.stop(now + duration + 0.05);
      osc2.stop(now + duration + 0.05);
    }

    _startMusicLoop() {
      if (this.isPlayingMusic) return;
      this.isPlayingMusic = true;
      this._startDrone();

      // Escala Re Dórico (D Dorian - estilo Cantigas / Scarborough Fair):
      // D3=146.83, F3=174.61, G3=196.00, A3=220.00, C4=261.63,
      // D4=293.66, E4=329.63, F4=349.23, G4=392.00, A4=440.00, B4=493.88, C5=523.25
      const tavernMelody = [
        [293.66, 146.83], null, [329.63], [349.23],
        [440.00, 220.00], null, [392.00], [349.23],
        [329.63, 196.00], null, [261.63], [293.66],
        [220.00, 146.83], null, [293.66], null,
        [440.00, 174.61], null, [493.88], [523.25],
        [440.00, 220.00], null, [392.00], [349.23],
        [329.63, 196.00], [349.23], [329.63], [261.63],
        [293.66, 146.83], null, null, null
      ];

      // Melodía nocturna lenta y misteriosa (Re menor / Frigio antiguo)
      const nightMelody = [
        [293.66, 146.83], null, null, [311.13], // Eb4 frigio
        null, null, [261.63], null,
        [220.00, 110.00], null, null, [174.61],
        null, null, [146.83], null,
        [349.23, 174.61], null, null, [329.63],
        null, null, [293.66], null,
        [261.63, 130.81], null, [220.00], null,
        [146.83], null, null, null
      ];

      const tick = () => {
        if (!this.isPlayingMusic) return;
        const isNight = (this.mood === "night" || this.mood === "witch");
        const pattern = isNight ? nightMelody : tavernMelody;
        const chord = pattern[this.step % pattern.length];

        if (chord && this.ctx && this.ctx.state === "running") {
          chord.forEach((note, idx) => {
            const vel = idx === 0 ? (isNight ? 0.24 : 0.30) : 0.19;
            const dur = isNight ? 2.1 : 1.35;
            this._pluckLute(note, dur, vel, isNight);
          });
        }

        this.step++;
        const tempoMs = isNight ? 560 : 370;
        this.seqTimer = setTimeout(tick, tempoMs);
      };

      tick();
    }

    _stopMusicLoop() {
      this.isPlayingMusic = false;
      if (this.seqTimer) {
        clearTimeout(this.seqTimer);
        this.seqTimer = null;
      }
      this._stopDrone();
    }

    // ---------------- EFECTOS DE SONIDO (SFX) ----------------

    /** Aullido de lobo lejano + brisa nocturna cuando cae la noche */
    playNightfall() {
      this.init();
      if (!this.ctx || !this.sfxEnabled) return;
      if (this.ctx.state === "suspended") this.ctx.resume();
      const now = this.ctx.currentTime;

      // 1. Golpe grave de tambor nocturno
      const drum = this.ctx.createOscillator();
      const drumGain = this.ctx.createGain();
      drum.type = "sine";
      drum.frequency.setValueAtTime(95, now);
      drum.frequency.exponentialRampToValueAtTime(36, now + 0.8);
      drumGain.gain.setValueAtTime(0.55, now);
      drumGain.gain.exponentialRampToValueAtTime(0.001, now + 1.1);
      drum.connect(drumGain);
      drumGain.connect(this.sfxGain);
      drum.start(now);
      drum.stop(now + 1.15);

      // 2. Viento frío nocturno (ruido filtrado)
      const bufSize = Math.floor(this.ctx.sampleRate * 2.8);
      const noiseBuf = this.ctx.createBuffer(1, bufSize, this.ctx.sampleRate);
      const out = noiseBuf.getChannelData(0);
      for (let i = 0; i < bufSize; i++) out[i] = Math.random() * 2 - 1;
      const noise = this.ctx.createBufferSource();
      noise.buffer = noiseBuf;
      const windFilter = this.ctx.createBiquadFilter();
      windFilter.type = "bandpass";
      windFilter.frequency.setValueAtTime(340, now);
      windFilter.frequency.linearRampToValueAtTime(620, now + 1.3);
      windFilter.frequency.linearRampToValueAtTime(280, now + 2.7);
      windFilter.Q.value = 3.5;
      const windGain = this.ctx.createGain();
      windGain.gain.setValueAtTime(0.001, now);
      windGain.gain.linearRampToValueAtTime(0.18, now + 0.9);
      windGain.gain.exponentialRampToValueAtTime(0.001, now + 2.75);
      noise.connect(windFilter);
      windFilter.connect(windGain);
      windGain.connect(this.sfxGain);
      noise.start(now);

      // 3. Aullido de lobo lejano con formante y vibrato
      const howlStart = now + 0.28;
      const howl = this.ctx.createOscillator();
      const howl2 = this.ctx.createOscillator();
      const vib = this.ctx.createOscillator();
      const vibGain = this.ctx.createGain();
      const formant = this.ctx.createBiquadFilter();
      const howlGain = this.ctx.createGain();

      howl.type = "sawtooth";
      howl.frequency.setValueAtTime(245, howlStart);
      howl.frequency.exponentialRampToValueAtTime(465, howlStart + 0.65);
      howl.frequency.setValueAtTime(465, howlStart + 1.25);
      howl.frequency.exponentialRampToValueAtTime(290, howlStart + 2.35);

      howl2.type = "sine";
      howl2.frequency.setValueAtTime(490, howlStart);
      howl2.frequency.exponentialRampToValueAtTime(930, howlStart + 0.65);
      howl2.frequency.exponentialRampToValueAtTime(580, howlStart + 2.35);
      const h2Gain = this.ctx.createGain();
      h2Gain.gain.value = 0.22;

      vib.frequency.value = 5.2;
      vibGain.gain.value = 7.5;
      vib.connect(vibGain);
      vibGain.connect(howl.frequency);

      formant.type = "bandpass";
      formant.frequency.setValueAtTime(520, howlStart);
      formant.frequency.linearRampToValueAtTime(760, howlStart + 0.8);
      formant.frequency.linearRampToValueAtTime(440, howlStart + 2.35);
      formant.Q.value = 2.4;

      howlGain.gain.setValueAtTime(0.001, howlStart);
      howlGain.gain.linearRampToValueAtTime(0.34, howlStart + 0.55);
      howlGain.gain.setValueAtTime(0.30, howlStart + 1.35);
      howlGain.gain.exponentialRampToValueAtTime(0.0008, howlStart + 2.45);

      howl.connect(formant);
      howl2.connect(h2Gain);
      h2Gain.connect(formant);
      formant.connect(howlGain);
      howlGain.connect(this.sfxGain);

      howl.start(howlStart);
      howl2.start(howlStart);
      vib.start(howlStart);
      howl.stop(howlStart + 2.5);
      howl2.stop(howlStart + 2.5);
      vib.stop(howlStart + 2.5);
    }

    /** Campana de iglesia medieval (doble toque de difuntos) cuando muere alguien */
    playDeathBell() {
      this.init();
      if (!this.ctx || !this.sfxEnabled) return;
      if (this.ctx.state === "suspended") this.ctx.resume();

      const strikeBell = (offsetSec, baseFreq, gainScale) => {
        const t0 = this.ctx.currentTime + offsetSec;
        // Parciales inarmónicos reales de campana de bronce/hierro
        const partials = [
          { mult: 0.5, amp: 0.35, dur: 3.4 },
          { mult: 1.0, amp: 0.65, dur: 3.0 },
          { mult: 1.2, amp: 0.45, dur: 2.3 }, // tercera menor metálica de campana
          { mult: 1.5, amp: 0.30, dur: 1.9 },
          { mult: 2.0, amp: 0.25, dur: 1.5 },
          { mult: 2.76, amp: 0.14, dur: 0.9 },
          { mult: 3.4, amp: 0.09, dur: 0.6 }
        ];

        partials.forEach(p => {
          const osc = this.ctx.createOscillator();
          const g = this.ctx.createGain();
          osc.type = "sine";
          osc.frequency.setValueAtTime(baseFreq * p.mult, t0);
          g.gain.setValueAtTime(0.001, t0);
          g.gain.linearRampToValueAtTime(p.amp * gainScale, t0 + 0.012);
          g.gain.exponentialRampToValueAtTime(0.0007, t0 + p.dur);
          osc.connect(g);
          g.connect(this.sfxGain);
          osc.start(t0);
          osc.stop(t0 + p.dur + 0.05);
        });

        // Golpe metálico del badajo
        const thud = this.ctx.createOscillator();
        const tg = this.ctx.createGain();
        thud.type = "triangle";
        thud.frequency.setValueAtTime(125, t0);
        thud.frequency.exponentialRampToValueAtTime(44, t0 + 0.35);
        tg.gain.setValueAtTime(0.45 * gainScale, t0);
        tg.gain.exponentialRampToValueAtTime(0.001, t0 + 0.38);
        thud.connect(tg);
        tg.connect(this.sfxGain);
        thud.start(t0);
        thud.stop(t0 + 0.4);
      };

      strikeBell(0.0, 220.0, 0.58);   // La3
      strikeBell(1.25, 174.61, 0.65); // Fa3 (intervalo fúnebre descendente)
    }

    /** Cuerno medieval de alborada al amanecer */
    playDawnHorn() {
      this.init();
      if (!this.ctx || !this.sfxEnabled) return;
      if (this.ctx.state === "suspended") this.ctx.resume();
      const now = this.ctx.currentTime;

      const notes = [
        { f: 293.66, start: 0.0, dur: 0.42 }, // D4
        { f: 440.00, start: 0.38, dur: 0.95 } // A4
      ];
      notes.forEach(n => {
        const t = now + n.start;
        const osc = this.ctx.createOscillator();
        const filter = this.ctx.createBiquadFilter();
        const g = this.ctx.createGain();
        osc.type = "sawtooth";
        osc.frequency.setValueAtTime(n.f, t);
        filter.type = "lowpass";
        filter.frequency.setValueAtTime(950, t);
        g.gain.setValueAtTime(0.001, t);
        g.gain.linearRampToValueAtTime(0.28, t + 0.09);
        g.gain.exponentialRampToValueAtTime(0.001, t + n.dur);
        osc.connect(filter);
        filter.connect(g);
        g.connect(this.sfxGain);
        osc.start(t);
        osc.stop(t + n.dur + 0.05);
      });
    }

    /** Cuerda de ballesta cuando se activa el disparo del Cazador */
    playHunterAlert() {
      this.init();
      if (!this.ctx || !this.sfxEnabled) return;
      if (this.ctx.state === "suspended") this.ctx.resume();
      const now = this.ctx.currentTime;
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = "sawtooth";
      osc.frequency.setValueAtTime(380, now);
      osc.frequency.exponentialRampToValueAtTime(115, now + 0.26);
      g.gain.setValueAtTime(0.45, now);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.3);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(now);
      osc.stop(now + 0.32);
    }

    /** Fanfarria medieval al terminar la partida */
    playVictoryFanfare() {
      this.init();
      if (!this.ctx || !this.sfxEnabled) return;
      if (this.ctx.state === "suspended") this.ctx.resume();
      const seq = [
        { f: 293.66, t: 0.0, d: 0.25 },
        { f: 349.23, t: 0.22, d: 0.25 },
        { f: 440.00, t: 0.44, d: 0.28 },
        { f: 587.33, t: 0.72, d: 1.15 }
      ];
      const now = this.ctx.currentTime;
      seq.forEach(n => {
        const osc = this.ctx.createOscillator();
        const filt = this.ctx.createBiquadFilter();
        const g = this.ctx.createGain();
        osc.type = "sawtooth";
        osc.frequency.setValueAtTime(n.f, now + n.t);
        filt.type = "lowpass";
        filt.frequency.value = 1400;
        g.gain.setValueAtTime(0.001, now + n.t);
        g.gain.linearRampToValueAtTime(0.28, now + n.t + 0.04);
        g.gain.exponentialRampToValueAtTime(0.001, now + n.t + n.d);
        osc.connect(filt);
        filt.connect(g);
        g.connect(this.sfxGain);
        osc.start(now + n.t);
        osc.stop(now + n.t + n.d + 0.05);
      });
    }

    /** Sello de lacre suave (UI) */
    playSealStamp() {
      this.init();
      if (!this.ctx || !this.sfxEnabled) return;
      if (this.ctx.state === "suspended") this.ctx.resume();
      const now = this.ctx.currentTime;
      const osc = this.ctx.createOscillator();
      const g = this.ctx.createGain();
      osc.type = "triangle";
      osc.frequency.setValueAtTime(160, now);
      osc.frequency.exponentialRampToValueAtTime(62, now + 0.09);
      g.gain.setValueAtTime(0.22, now);
      g.gain.exponentialRampToValueAtTime(0.001, now + 0.11);
      osc.connect(g);
      g.connect(this.sfxGain);
      osc.start(now);
      osc.stop(now + 0.12);
    }
  }

  window.MedievalAudioEngine = MedievalAudioEngine;
})();
