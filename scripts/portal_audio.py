"""v7.2 Per-Character Differentiated Web Audio Synthesizer Engine.

Pure offline, in-memory Web Audio API synthesis with:
- Zero external URLs, zero data-URI <audio> elements, zero fetch('data:...')
- Distinct DSP timbre & melodic motif profiles for all 21 built-in pets,
  Track-2 official import catalog entries (ref-*), and category fallbacks
- Global mute persistence (localStorage 'qimo_v7_muted') + topbar #audio-mute-btn
- Lazy gesture-gated AudioContext unlock wrapped in try/catch for headless safety
"""

CSS = r"""
/* ===== v7.2 Global Audio Toggle Pill ===== */
#topbar #audio-mute-btn,
.audio-mute-btn{
  display:inline-flex;align-items:center;justify-content:center;flex:none;
  width:34px;min-width:34px;height:34px;min-height:34px;padding:0;
  border-radius:999px;cursor:pointer;line-height:1;font-size:.92rem;
  border:1px solid color-mix(in srgb,var(--accent) 26%,var(--line));
  background:color-mix(in srgb,var(--surface) 86%,var(--sub));
  color:var(--ink);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.65);
  transition:transform .18s ease,border-color .18s ease,background-color .18s ease,opacity .18s ease;
}
#topbar #audio-mute-btn:hover,
.audio-mute-btn:hover{
  transform:translateY(-1px);
  border-color:var(--accent);
  background:var(--wash);
}
#topbar #audio-mute-btn:active,
.audio-mute-btn:active{transform:scale(.93)}
#topbar #audio-mute-btn[data-muted="true"],
.audio-mute-btn[data-muted="true"]{
  opacity:.72;
  color:var(--muted);
  border-color:var(--line);
  background:var(--sub);
}
:root[data-theme=dark] #topbar #audio-mute-btn,
:root[data-theme=dark] .audio-mute-btn{
  background:rgba(25,32,60,.86);
  border-color:rgba(140,180,220,.30);
  color:#e2e8f0;
  box-shadow:inset 0 1px 0 rgba(255,255,255,.12);
}
:root[data-theme=dark] #topbar #audio-mute-btn[data-muted="true"],
:root[data-theme=dark] .audio-mute-btn[data-muted="true"]{
  background:rgba(18,22,38,.78);
  border-color:rgba(140,180,220,.16);
  color:var(--muted);
}
@media(max-width:768px){
  #topbar #audio-mute-btn{
    display:inline-flex!important;
    flex:none!important;
    width:34px!important;
    min-width:34px!important;
    height:34px!important;
    min-height:34px!important;
    padding:0!important;
    font-size:.9rem!important;
  }
}
"""

JS = r"""
(() => {
  const MUTE_LS = 'qimo_v7_muted';
  const SCALES = {
    pentatonic: [0, 2, 4, 7, 9, 12],
    major: [0, 2, 4, 5, 7, 9, 11, 12],
    minor: [0, 2, 3, 5, 7, 8, 10, 12],
    harmonic_minor: [0, 2, 3, 5, 7, 8, 11, 12],
    dorian: [0, 2, 3, 5, 7, 9, 10, 12],
    lydian: [0, 2, 4, 6, 7, 9, 11, 12],
    japanese_hirajoshi: [0, 2, 3, 7, 8, 12],
    chiptune_arp: [0, 4, 7, 11, 12, 16]
  };

  /* 21 built-in pets + Track-2 official catalog presets + category fallbacks */
  const PET_AUDIO_PRESETS = {
    'deep-whale': {
      preset: 'whale-hydro', waveform: 'triangle', harmWave: 'sine', baseHz: 293.66,
      scale: SCALES.pentatonic, harmRatio: 0.5, harmMix: 0.34,
      filterType: 'lowpass', filterFreq: 980, filterQ: 6.2,
      glide: 0.09, tempoMs: 105, decay: 0.24, vibratoHz: 0, drive: 0, fmDepth: 0
    },
    'grok-ani': {
      preset: 'gothic-synth', waveform: 'sawtooth', harmWave: 'square', baseHz: 246.94,
      scale: [0, 2, 3, 7, 8, 12], harmRatio: 1.498, harmMix: 0.32,
      filterType: 'lowpass', filterFreq: 1850, filterQ: 3.6,
      glide: 0.025, tempoMs: 82, decay: 0.19, vibratoHz: 4.2, drive: 10, fmDepth: 0
    },
    'prism-twin': {
      preset: 'neko-chiptune', waveform: 'square', harmWave: 'triangle', baseHz: 659.25,
      scale: SCALES.chiptune_arp, harmRatio: 2.0, harmMix: 0.26,
      filterType: 'lowpass', filterFreq: 3600, filterQ: 1.5,
      glide: 0.015, tempoMs: 58, decay: 0.14, vibratoHz: 0, drive: 0, fmDepth: 0
    },
    'miku-diva': {
      preset: 'vocaloid-lead', waveform: 'sawtooth', harmWave: 'sine', baseHz: 587.33,
      scale: SCALES.major, harmRatio: 2.0, harmMix: 0.24,
      filterType: 'lowpass', filterFreq: 3200, filterQ: 2.6,
      glide: 0.045, tempoMs: 76, decay: 0.21, vibratoHz: 5.8, drive: 0, fmDepth: 0
    },
    'bocchi-rock': {
      preset: 'crunchy-guitar', waveform: 'sawtooth', harmWave: 'square', baseHz: 329.63,
      scale: SCALES.dorian, harmRatio: 1.5, harmMix: 0.30,
      filterType: 'lowpass', filterFreq: 2350, filterQ: 2.2,
      glide: 0.02, tempoMs: 68, decay: 0.16, vibratoHz: 0, drive: 20, fmDepth: 0
    },
    'frieren-mage': {
      preset: 'crystal-flute', waveform: 'sine', harmWave: 'sine', baseHz: 698.46,
      scale: SCALES.lydian, harmRatio: 3.0, harmMix: 0.16,
      filterType: 'lowpass', filterFreq: 3400, filterQ: 1.8,
      glide: 0.055, tempoMs: 96, decay: 0.25, vibratoHz: 4.6, drive: 0, fmDepth: 0, breath: 0.025
    },
    'kitsune-miko': {
      preset: 'koto-suzu', waveform: 'triangle', harmWave: 'sine', baseHz: 622.25,
      scale: SCALES.japanese_hirajoshi, harmRatio: 2.76, harmMix: 0.28,
      filterType: 'lowpass', filterFreq: 3900, filterQ: 2.5,
      glide: 0.012, tempoMs: 74, decay: 0.20, vibratoHz: 0, drive: 0, fmDepth: 0, bell: 0.22
    },
    'ojou-crimson': {
      preset: 'ojou-harpsichord', waveform: 'square', harmWave: 'sawtooth', baseHz: 523.25,
      scale: SCALES.harmonic_minor, harmRatio: 2.0, harmMix: 0.32,
      filterType: 'lowpass', filterFreq: 4100, filterQ: 2.0,
      glide: 0.008, tempoMs: 62, decay: 0.15, vibratoHz: 0, drive: 4, fmDepth: 0
    },
    'amber-muse': {
      preset: 'saint-harp', waveform: 'triangle', harmWave: 'sine', baseHz: 440.0,
      scale: SCALES.major, harmRatio: 2.0, harmMix: 0.24,
      filterType: 'lowpass', filterFreq: 2600, filterQ: 1.2,
      glide: 0.02, tempoMs: 88, decay: 0.22, vibratoHz: 0, drive: 0, fmDepth: 0
    },
    'emerald-core': {
      preset: 'secretary-glass', waveform: 'sine', harmWave: 'triangle', baseHz: 554.37,
      scale: SCALES.pentatonic, harmRatio: 2.5, harmMix: 0.22,
      filterType: 'lowpass', filterFreq: 3300, filterQ: 1.5,
      glide: 0.01, tempoMs: 72, decay: 0.17, vibratoHz: 0, drive: 0, fmDepth: 0
    },
    'eva-pilot': {
      preset: 'mecha-chime', waveform: 'sine', harmWave: 'sine', baseHz: 493.88,
      scale: SCALES.minor, harmRatio: 2.41, harmMix: 0.26,
      filterType: 'bandpass', filterFreq: 2900, filterQ: 2.8,
      glide: 0.008, tempoMs: 70, decay: 0.18, vibratoHz: 0, drive: 0, fmDepth: 0
    },
    'lucy-netrunner': {
      preset: 'cyber-fm', waveform: 'sawtooth', harmWave: 'sine', baseHz: 392.0,
      scale: SCALES.dorian, harmRatio: 2.5, harmMix: 0.26,
      filterType: 'lowpass', filterFreq: 2800, filterQ: 3.8,
      glide: 0.075, tempoMs: 78, decay: 0.20, vibratoHz: 0, drive: 6, fmDepth: 95
    },
    'anya-peanut': {
      preset: 'peanut-xylo', waveform: 'triangle', harmWave: 'sine', baseHz: 783.99,
      scale: SCALES.pentatonic, harmRatio: 3.0, harmMix: 0.20,
      filterType: 'lowpass', filterFreq: 3600, filterQ: 1.1,
      glide: 0.018, tempoMs: 64, decay: 0.12, vibratoHz: 0, drive: 0, fmDepth: 0
    },
    'haori-slayer': {
      preset: 'bamboo-taiko', waveform: 'triangle', harmWave: 'sine', baseHz: 349.23,
      scale: SCALES.japanese_hirajoshi, harmRatio: 0.5, harmMix: 0.32,
      filterType: 'lowpass', filterFreq: 1950, filterQ: 2.4,
      glide: 0.03, tempoMs: 84, decay: 0.19, vibratoHz: 0, drive: 0, fmDepth: 0, perc: 0.24
    },
    'violet-doll': {
      preset: 'typewriter-musicbox', waveform: 'sine', harmWave: 'triangle', baseHz: 659.25,
      scale: SCALES.lydian, harmRatio: 2.0, harmMix: 0.28,
      filterType: 'lowpass', filterFreq: 3900, filterQ: 1.6,
      glide: 0.01, tempoMs: 80, decay: 0.21, vibratoHz: 0, drive: 0, fmDepth: 0, bell: 0.18
    },
    'twilight-comet': {
      preset: 'starry-bell', waveform: 'sine', harmWave: 'sine', baseHz: 587.33,
      scale: SCALES.pentatonic, harmRatio: 2.0, harmMix: 0.25,
      filterType: 'lowpass', filterFreq: 3200, filterQ: 1.4,
      glide: 0.03, tempoMs: 92, decay: 0.23, vibratoHz: 3.5, drive: 0, fmDepth: 0
    },
    'lumina': {
      preset: 'starlight-chime', waveform: 'triangle', harmWave: 'sine', baseHz: 739.99,
      scale: SCALES.lydian, harmRatio: 2.0, harmMix: 0.28,
      filterType: 'lowpass', filterFreq: 3600, filterQ: 1.5,
      glide: 0.025, tempoMs: 78, decay: 0.20, vibratoHz: 0, drive: 0, fmDepth: 0, bell: 0.16
    },
    'mochi-cat': {
      preset: 'mochi-marimba', waveform: 'sine', harmWave: 'triangle', baseHz: 523.25,
      scale: SCALES.pentatonic, harmRatio: 2.0, harmMix: 0.20,
      filterType: 'lowpass', filterFreq: 2500, filterQ: 1.3,
      glide: 0.065, tempoMs: 82, decay: 0.16, vibratoHz: 0, drive: 0, fmDepth: 0
    },
    'tomato-knight': {
      preset: 'brass-fanfare', waveform: 'sawtooth', harmWave: 'triangle', baseHz: 440.0,
      scale: [0, 4, 7, 12], harmRatio: 1.5, harmMix: 0.28,
      filterType: 'lowpass', filterFreq: 2200, filterQ: 2.1,
      glide: 0.015, tempoMs: 74, decay: 0.16, vibratoHz: 0, drive: 5, fmDepth: 0
    },
    'owl-scholar': {
      preset: 'owl-woodwind', waveform: 'triangle', harmWave: 'sine', baseHz: 261.63,
      scale: SCALES.dorian, harmRatio: 0.5, harmMix: 0.22,
      filterType: 'lowpass', filterFreq: 1400, filterQ: 2.0,
      glide: 0.04, tempoMs: 100, decay: 0.23, vibratoHz: 3.2, drive: 0, fmDepth: 0
    },
    'shiba-rocket': {
      preset: 'rocket-8bit', waveform: 'square', harmWave: 'square', baseHz: 493.88,
      scale: SCALES.chiptune_arp, harmRatio: 2.0, harmMix: 0.24,
      filterType: 'lowpass', filterFreq: 3000, filterQ: 1.8,
      glide: 0.075, tempoMs: 60, decay: 0.14, vibratoHz: 0, drive: 0, fmDepth: 0
    },

    /* Track-2 Official Import Catalog Presets (ref-*) */
    'ref-deepseek': { preset: 'whale-hydro', waveform: 'triangle', harmWave: 'sine', baseHz: 311.13, scale: SCALES.pentatonic, harmRatio: 0.5, harmMix: 0.34, filterType: 'lowpass', filterFreq: 1020, filterQ: 6.0, glide: 0.085, tempoMs: 100, decay: 0.23, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-gpt-dragon': { preset: 'dragon-celesta', waveform: 'sine', harmWave: 'triangle', baseHz: 587.33, scale: SCALES.lydian, harmRatio: 2.0, harmMix: 0.26, filterType: 'lowpass', filterFreq: 3400, filterQ: 1.7, glide: 0.03, tempoMs: 84, decay: 0.22, vibratoHz: 0, drive: 0, fmDepth: 0, bell: 0.18 },
    'ref-openai-dots': { preset: 'dots-pulse', waveform: 'sine', harmWave: 'sine', baseHz: 523.25, scale: SCALES.pentatonic, harmRatio: 2.5, harmMix: 0.20, filterType: 'lowpass', filterFreq: 3000, filterQ: 1.4, glide: 0.015, tempoMs: 68, decay: 0.15, vibratoHz: 0, drive: 0, fmDepth: 45 },
    'ref-claude-sunflower': { preset: 'saint-harp', waveform: 'triangle', harmWave: 'sine', baseHz: 587.33, scale: [0, 4, 7, 11, 12], harmRatio: 2.0, harmMix: 0.25, filterType: 'lowpass', filterFreq: 2750, filterQ: 1.3, glide: 0.02, tempoMs: 86, decay: 0.22, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-gemini': { preset: 'neko-chiptune', waveform: 'square', harmWave: 'triangle', baseHz: 659.25, scale: SCALES.chiptune_arp, harmRatio: 2.0, harmMix: 0.26, filterType: 'lowpass', filterFreq: 3500, filterQ: 1.6, glide: 0.018, tempoMs: 60, decay: 0.15, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-grok-ani': { preset: 'gothic-synth', waveform: 'sawtooth', harmWave: 'square', baseHz: 246.94, scale: [0, 2, 3, 7, 8, 12], harmRatio: 1.498, harmMix: 0.32, filterType: 'lowpass', filterFreq: 1850, filterQ: 3.6, glide: 0.025, tempoMs: 82, decay: 0.19, vibratoHz: 4.2, drive: 10, fmDepth: 0 },
    'ref-grok-vampire': { preset: 'vampire-organ', waveform: 'sawtooth', harmWave: 'square', baseHz: 220.0, scale: SCALES.harmonic_minor, harmRatio: 2.0, harmMix: 0.34, filterType: 'lowpass', filterFreq: 1750, filterQ: 3.8, glide: 0.03, tempoMs: 88, decay: 0.22, vibratoHz: 4.8, drive: 12, fmDepth: 0 },
    'ref-qwen': { preset: 'qwen-guzheng', waveform: 'triangle', harmWave: 'sine', baseHz: 523.25, scale: SCALES.pentatonic, harmRatio: 2.0, harmMix: 0.28, filterType: 'lowpass', filterFreq: 3400, filterQ: 2.2, glide: 0.02, tempoMs: 74, decay: 0.20, vibratoHz: 0, drive: 0, fmDepth: 0, bell: 0.14 },
    'ref-kimi': { preset: 'kimi-lunar', waveform: 'sine', harmWave: 'sine', baseHz: 622.25, scale: SCALES.lydian, harmRatio: 2.5, harmMix: 0.22, filterType: 'lowpass', filterFreq: 3100, filterQ: 1.9, glide: 0.04, tempoMs: 92, decay: 0.24, vibratoHz: 4.0, drive: 0, fmDepth: 0 },
    'ref-glm': { preset: 'glm-fox', waveform: 'triangle', harmWave: 'sine', baseHz: 554.37, scale: SCALES.dorian, harmRatio: 2.0, harmMix: 0.22, filterType: 'lowpass', filterFreq: 2900, filterQ: 1.7, glide: 0.035, tempoMs: 72, decay: 0.17, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-doubao': { preset: 'doubao-pop', waveform: 'triangle', harmWave: 'sine', baseHz: 659.25, scale: SCALES.major, harmRatio: 2.0, harmMix: 0.22, filterType: 'lowpass', filterFreq: 3200, filterQ: 1.4, glide: 0.03, tempoMs: 68, decay: 0.15, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-wenxin': { preset: 'wenxin-ink', waveform: 'sine', harmWave: 'triangle', baseHz: 392.0, scale: SCALES.pentatonic, harmRatio: 2.0, harmMix: 0.20, filterType: 'lowpass', filterFreq: 2100, filterQ: 1.8, glide: 0.045, tempoMs: 94, decay: 0.23, vibratoHz: 3.4, drive: 0, fmDepth: 0 },
    'ref-minimax': { preset: 'minimax-conch', waveform: 'sine', harmWave: 'triangle', baseHz: 440.0, scale: SCALES.lydian, harmRatio: 1.5, harmMix: 0.28, filterType: 'bandpass', filterFreq: 1650, filterQ: 3.2, glide: 0.06, tempoMs: 90, decay: 0.24, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-hunyuan': { preset: 'hunyuan-taiji', waveform: 'triangle', harmWave: 'sine', baseHz: 349.23, scale: SCALES.pentatonic, harmRatio: 0.5, harmMix: 0.30, filterType: 'lowpass', filterFreq: 1800, filterQ: 2.3, glide: 0.04, tempoMs: 92, decay: 0.22, vibratoHz: 0, drive: 0, fmDepth: 0, perc: 0.18 },
    'ref-mistral': { preset: 'mistral-breeze', waveform: 'triangle', harmWave: 'sine', baseHz: 493.88, scale: SCALES.dorian, harmRatio: 2.0, harmMix: 0.24, filterType: 'lowpass', filterFreq: 2600, filterQ: 1.6, glide: 0.03, tempoMs: 78, decay: 0.18, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-llama': { preset: 'llama-bounce', waveform: 'triangle', harmWave: 'square', baseHz: 440.0, scale: SCALES.major, harmRatio: 1.5, harmMix: 0.18, filterType: 'lowpass', filterFreq: 2400, filterQ: 1.5, glide: 0.04, tempoMs: 74, decay: 0.16, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-copilot-mico': { preset: 'mico-chime', waveform: 'sine', harmWave: 'triangle', baseHz: 698.46, scale: SCALES.major, harmRatio: 2.0, harmMix: 0.22, filterType: 'lowpass', filterFreq: 3500, filterQ: 1.3, glide: 0.02, tempoMs: 70, decay: 0.16, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-mimo': { preset: 'mimo-rabbit', waveform: 'triangle', harmWave: 'sine', baseHz: 783.99, scale: SCALES.pentatonic, harmRatio: 2.0, harmMix: 0.22, filterType: 'lowpass', filterFreq: 3600, filterQ: 1.4, glide: 0.025, tempoMs: 64, decay: 0.14, vibratoHz: 0, drive: 0, fmDepth: 0 },
    'ref-neuro': { preset: 'neuro-synth', waveform: 'square', harmWave: 'sawtooth', baseHz: 659.25, scale: SCALES.chiptune_arp, harmRatio: 2.0, harmMix: 0.28, filterType: 'lowpass', filterFreq: 3400, filterQ: 2.4, glide: 0.02, tempoMs: 62, decay: 0.16, vibratoHz: 6.2, drive: 8, fmDepth: 55 }
  };

  const CATEGORY_FALLBACKS = {
    ai: {
      preset: 'ai-synth', waveform: 'triangle', harmWave: 'sine', baseHz: 523.25,
      scale: SCALES.lydian, harmRatio: 2.0, harmMix: 0.24,
      filterType: 'lowpass', filterFreq: 2800, filterQ: 1.8,
      glide: 0.03, tempoMs: 76, decay: 0.18, vibratoHz: 0, drive: 0, fmDepth: 0
    },
    anime: {
      preset: 'anime-chime', waveform: 'triangle', harmWave: 'sine', baseHz: 587.33,
      scale: SCALES.major, harmRatio: 2.0, harmMix: 0.25,
      filterType: 'lowpass', filterFreq: 3200, filterQ: 1.6,
      glide: 0.025, tempoMs: 78, decay: 0.19, vibratoHz: 3.5, drive: 0, fmDepth: 0
    },
    mascot: {
      preset: 'mascot-marimba', waveform: 'sine', harmWave: 'triangle', baseHz: 493.88,
      scale: SCALES.pentatonic, harmRatio: 2.0, harmMix: 0.22,
      filterType: 'lowpass', filterFreq: 2400, filterQ: 1.4,
      glide: 0.04, tempoMs: 82, decay: 0.17, vibratoHz: 0, drive: 0, fmDepth: 0
    }
  };

  let audioCtx = null;
  let noiseBuf = null;
  let shaperCurves = {};
  let gestureBound = false;

  function readMutedPref() {
    try {
      const ls = localStorage.getItem(MUTE_LS);
      if (ls === '1' || ls === 'true') return true;
      if (ls === '0' || ls === 'false') return false;
    } catch (_) {}
    try {
      const st = window.__QIMO_STATE__ || (typeof state !== 'undefined' ? state : null);
      if (st && st.preferences && st.preferences.audioMuted && typeof st.preferences.audioMuted.value === 'boolean') {
        return st.preferences.audioMuted.value;
      }
    } catch (_) {}
    return false;
  }

  let muted = readMutedPref();

  function syncMuteTargets() {
    try {
      localStorage.setItem(MUTE_LS, muted ? '1' : '0');
    } catch (_) {}
    try {
      const ws = window.__QIMO_STATE__;
      if (ws && typeof ws === 'object') {
        if (!ws.preferences || typeof ws.preferences !== 'object') ws.preferences = {};
        ws.preferences.audioMuted = { updated_at: Date.now(), value: Boolean(muted) };
      }
      if (typeof state !== 'undefined' && state && typeof state === 'object' && state.preferences) {
        state.preferences.audioMuted = { updated_at: Date.now(), value: Boolean(muted) };
      }
    } catch (_) {}
    const btn = document.getElementById('audio-mute-btn');
    if (btn) {
      btn.textContent = muted ? '🔇' : '🔊';
      btn.dataset.muted = muted ? 'true' : 'false';
      btn.setAttribute('aria-pressed', muted ? 'true' : 'false');
      btn.setAttribute('aria-label', muted ? '音效已静音（点击开启）' : '音效已开启（点击静音）');
      btn.title = muted ? '全局音效已静音（点击开启）' : '全局音效开关（点击静音）';
    }
  }

  function getPresetByRefId(id) {
    if (!id) return null;
    if (PET_AUDIO_PRESETS[id]) return PET_AUDIO_PRESETS[id];
    if (id.startsWith('ref-')) {
      for (const key of Object.keys(PET_AUDIO_PRESETS)) {
        if (key.startsWith('ref-') && (id.includes(key.slice(4)) || key.includes(id.slice(4)))) {
          return PET_AUDIO_PRESETS[key];
        }
      }
    }
    return null;
  }

  function findPetMetadata(petId) {
    try {
      if (!petId && typeof window.__QIMO_GET_ACTIVE_PET__ === 'function') {
        const active = window.__QIMO_GET_ACTIVE_PET__();
        if (active) return active;
      }
      const bundle = window.__QIMO_THEME_BUNDLE__ || (typeof course !== 'undefined' ? course?.themeBundle : null) || {};
      const pets = Array.isArray(bundle.pets) ? bundle.pets : [];
      const cat = Array.isArray(bundle.importCatalog) ? bundle.importCatalog : [];
      if (petId) {
        const found = pets.find((p) => p && p.id === petId) || cat.find((p) => p && p.id === petId);
        if (found) return found;
        try {
          const custom = JSON.parse(localStorage.getItem('qimo_v7_custom_pets') || '[]');
          if (Array.isArray(custom)) {
            const cp = custom.find((p) => p && p.id === petId);
            if (cp) return cp;
          }
        } catch (_) {}
        return null;
      }
      const dsId = document.documentElement.dataset.pet;
      if (dsId) {
        const byDom = pets.find((p) => p && p.id === dsId);
        if (byDom) return byDom;
      }
      return pets[0] || null;
    } catch (_) {
      return null;
    }
  }

  function normalizeProfile(raw, fallback) {
    const base = { ...fallback, ...(raw && typeof raw === 'object' ? raw : {}) };
    const allowedWave = ['sine', 'triangle', 'square', 'sawtooth'];
    base.waveform = allowedWave.includes(base.waveform) ? base.waveform : fallback.waveform;
    base.harmWave = allowedWave.includes(base.harmWave) ? base.harmWave : (fallback.harmWave || 'sine');
    const hz = Number(base.baseHz);
    base.baseHz = Number.isFinite(hz) ? Math.max(110, Math.min(1760, hz)) : fallback.baseHz;
    if (!Array.isArray(base.scale) || !base.scale.length) {
      base.scale = Array.isArray(SCALES[base.scale]) ? SCALES[base.scale] : fallback.scale;
    } else {
      base.scale = base.scale.map((n) => (Number.isFinite(Number(n)) ? Math.round(Number(n)) : 0));
    }
    base.harmRatio = Number.isFinite(Number(base.harmRatio)) ? Math.max(0.25, Math.min(6, Number(base.harmRatio))) : fallback.harmRatio;
    base.harmMix = Number.isFinite(Number(base.harmMix)) ? Math.max(0, Math.min(0.6, Number(base.harmMix))) : fallback.harmMix;
    base.filterFreq = Number.isFinite(Number(base.filterFreq)) ? Math.max(300, Math.min(8000, Number(base.filterFreq))) : fallback.filterFreq;
    base.filterQ = Number.isFinite(Number(base.filterQ)) ? Math.max(0.4, Math.min(12, Number(base.filterQ))) : (fallback.filterQ || 1.6);
    base.glide = Number.isFinite(Number(base.glide)) ? Math.max(0, Math.min(0.25, Number(base.glide))) : fallback.glide;
    base.tempoMs = Number.isFinite(Number(base.tempoMs)) ? Math.max(40, Math.min(220, Number(base.tempoMs))) : fallback.tempoMs;
    base.decay = Number.isFinite(Number(base.decay)) ? Math.max(0.06, Math.min(0.6, Number(base.decay))) : (fallback.decay || 0.18);
    return base;
  }

  function getProfile(petId) {
    const meta = findPetMetadata(petId);
    const id = petId || meta?.id || document.documentElement.dataset.pet || 'lumina';
    const cat = meta?.category || (id.startsWith('ref-') ? 'ai' : 'mascot');
    const fallback = getPresetByRefId(id) || CATEGORY_FALLBACKS[cat] || CATEGORY_FALLBACKS.mascot;
    const ext = meta && typeof meta.audioProfile === 'object' ? meta.audioProfile : null;
    if (ext) {
      const presetOverride = ext.preset ? Object.values(PET_AUDIO_PRESETS).find((p) => p.preset === ext.preset) : null;
      return normalizeProfile(ext, presetOverride || fallback);
    }
    return normalizeProfile(null, fallback);
  }

  function unlock() {
    try {
      const Ctor = window.AudioContext || window.webkitAudioContext;
      if (!Ctor) return null;
      if (!audioCtx) audioCtx = new Ctor();
      if (audioCtx.state === 'suspended') {
        audioCtx.resume().catch(() => {});
      }
      return audioCtx;
    } catch (_) {
      return null;
    }
  }

  function ensureNoiseBuffer(ctx) {
    if (noiseBuf && noiseBuf.sampleRate === ctx.sampleRate) return noiseBuf;
    const len = Math.max(1, Math.floor(ctx.sampleRate * 0.35));
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) data[i] = Math.random() * 2 - 1;
    noiseBuf = buf;
    return buf;
  }

  function getDistortionCurve(amount) {
    const k = Math.max(1, Math.min(40, Math.round(amount)));
    if (shaperCurves[k]) return shaperCurves[k];
    const n = 256;
    const curve = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      const x = (i * 2) / n - 1;
      curve[i] = ((3 + k) * x * 20 * (Math.PI / 180)) / (Math.PI + k * Math.abs(x));
    }
    shaperCurves[k] = curve;
    return curve;
  }

  function semiToHz(baseHz, semitones) {
    return baseHz * Math.pow(2, semitones / 12);
  }

  function scaleNote(profile, idx) {
    const sc = profile.scale && profile.scale.length ? profile.scale : SCALES.pentatonic;
    const len = sc.length;
    const oct = Math.floor(idx / len);
    const pos = ((idx % len) + len) % len;
    return semiToHz(profile.baseHz, sc[pos] + oct * 12);
  }

  function triggerVoice(ctx, profile, opts) {
    const now = ctx.currentTime + (opts.delay || 0);
    const dur = Math.max(0.05, opts.dur || profile.decay || 0.18);
    const vol = Math.max(0.004, Math.min(0.18, opts.vol || 0.065));
    const startHz = Math.max(60, Math.min(3600, opts.startHz || opts.freq || profile.baseHz));
    const endHz = Math.max(60, Math.min(3600, opts.endHz || opts.freq || startHz));

    const osc = ctx.createOscillator();
    osc.type = opts.waveform || profile.waveform || 'triangle';
    osc.frequency.setValueAtTime(startHz, now);
    if (Math.abs(endHz - startHz) > 0.5) {
      const gTime = Math.min(dur * 0.75, Math.max(0.018, opts.glide ?? profile.glide ?? 0.03));
      osc.frequency.exponentialRampToValueAtTime(endHz, now + gTime);
    }

    const filter = ctx.createBiquadFilter();
    filter.type = opts.filterType || profile.filterType || 'lowpass';
    filter.frequency.setValueAtTime(opts.filterFreq || profile.filterFreq || 2600, now);
    filter.Q.setValueAtTime(profile.filterQ || 1.6, now);

    const env = ctx.createGain();
    env.gain.setValueAtTime(0.0005, now);
    env.gain.exponentialRampToValueAtTime(vol, now + Math.min(0.022, dur * 0.25));
    env.gain.exponentialRampToValueAtTime(0.0004, now + dur);

    let lastNode = osc;
    if (profile.drive && profile.drive > 0) {
      const shaper = ctx.createWaveShaper();
      shaper.curve = getDistortionCurve(profile.drive);
      shaper.oversample = 'none';
      lastNode.connect(shaper);
      lastNode = shaper;
    }

    if (profile.fmDepth && profile.fmDepth > 0) {
      const mod = ctx.createOscillator();
      const modGain = ctx.createGain();
      mod.type = 'sine';
      mod.frequency.setValueAtTime(endHz * (profile.harmRatio || 2.0), now);
      modGain.gain.setValueAtTime(profile.fmDepth, now);
      modGain.gain.exponentialRampToValueAtTime(2, now + dur);
      mod.connect(modGain).connect(osc.frequency);
      mod.start(now);
      mod.stop(now + dur + 0.03);
    }

    if (profile.vibratoHz && profile.vibratoHz > 0 && dur >= 0.12) {
      const lfo = ctx.createOscillator();
      const lfoGain = ctx.createGain();
      lfo.type = 'sine';
      lfo.frequency.setValueAtTime(profile.vibratoHz, now);
      lfoGain.gain.setValueAtTime(Math.max(4, endHz * 0.015), now);
      lfo.connect(lfoGain).connect(osc.frequency);
      lfo.start(now);
      lfo.stop(now + dur + 0.03);
    }

    lastNode.connect(filter).connect(env).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + dur + 0.035);

    const hMix = opts.harmMix ?? profile.harmMix ?? 0;
    if (hMix > 0.01) {
      const hOsc = ctx.createOscillator();
      const hGain = ctx.createGain();
      hOsc.type = profile.harmWave || 'sine';
      const ratio = profile.harmRatio || 2.0;
      hOsc.frequency.setValueAtTime(Math.max(55, startHz * ratio), now);
      if (Math.abs(endHz - startHz) > 0.5) {
        const gTime = Math.min(dur * 0.75, Math.max(0.018, opts.glide ?? profile.glide ?? 0.03));
        hOsc.frequency.exponentialRampToValueAtTime(Math.max(55, endHz * ratio), now + gTime);
      }
      hGain.gain.setValueAtTime(0.0004, now);
      hGain.gain.exponentialRampToValueAtTime(vol * hMix, now + 0.014);
      hGain.gain.exponentialRampToValueAtTime(0.0003, now + dur * 0.9);
      hOsc.connect(hGain).connect(filter);
      hOsc.start(now);
      hOsc.stop(now + dur + 0.035);
    }

    if (profile.bell && profile.bell > 0 && !opts.noOrnament) {
      const bOsc = ctx.createOscillator();
      const bGain = ctx.createGain();
      bOsc.type = 'sine';
      bOsc.frequency.setValueAtTime(Math.min(4800, endHz * 3.17), now);
      bGain.gain.setValueAtTime(0.0004, now);
      bGain.gain.exponentialRampToValueAtTime(vol * profile.bell, now + 0.006);
      bGain.gain.exponentialRampToValueAtTime(0.0003, now + dur * 0.65);
      bOsc.connect(bGain).connect(ctx.destination);
      bOsc.start(now);
      bOsc.stop(now + dur * 0.7 + 0.02);
    }

    if ((profile.breath || profile.perc) && !opts.noOrnament) {
      triggerNoise(ctx, {
        delay: opts.delay || 0,
        dur: profile.perc ? 0.065 : 0.09,
        freq: profile.perc ? 420 : 2800,
        type: profile.perc ? 'lowpass' : 'bandpass',
        q: profile.perc ? 1.2 : 2.5,
        vol: vol * (profile.perc ? 0.55 : 0.35)
      });
    }
  }

  function triggerNoise(ctx, opts) {
    const now = ctx.currentTime + (opts.delay || 0);
    const dur = Math.max(0.03, opts.dur || 0.08);
    const src = ctx.createBufferSource();
    src.buffer = ensureNoiseBuffer(ctx);
    const flt = ctx.createBiquadFilter();
    flt.type = opts.type || 'bandpass';
    flt.frequency.setValueAtTime(opts.freq || 1600, now);
    flt.Q.setValueAtTime(opts.q || 1.4, now);
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0005, now);
    g.gain.exponentialRampToValueAtTime(Math.max(0.004, opts.vol || 0.04), now + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0003, now + dur);
    src.connect(flt).connect(g).connect(ctx.destination);
    src.start(now);
    src.stop(now + dur + 0.02);
  }

  function playNotes(ctx, profile, indices, stepSec, opts = {}) {
    const step = stepSec || (profile.tempoMs || 80) / 1000;
    indices.forEach((idx, pos) => {
      const f = scaleNote(profile, idx);
      const glideMul = profile.glide > 0.05 ? 0.86 : 0.96;
      triggerVoice(ctx, profile, {
        ...opts,
        delay: (opts.baseDelay || 0) + pos * step,
        startHz: f * glideMul,
        endHz: f
      });
    });
  }

  function play(eventName, opts = {}) {
    if (muted) return;
    try {
      const ctx = unlock();
      if (!ctx) return;
      const profile = getProfile(opts.petId);
      const step = (profile.tempoMs || 80) / 1000;
      const combo = Math.max(1, Math.min(12, Number(opts.combo) || 1));

      switch (eventName) {
        case 'ui_click': {
          triggerVoice(ctx, profile, {
            startHz: scaleNote(profile, 2),
            endHz: scaleNote(profile, 3),
            dur: 0.075,
            vol: 0.038,
            noOrnament: true
          });
          break;
        }
        case 'pet_poke': {
          const f0 = scaleNote(profile, 0);
          const f1 = scaleNote(profile, 2);
          triggerVoice(ctx, profile, { startHz: f0 * 0.9, endHz: f1, dur: profile.decay, vol: 0.062 });
          triggerVoice(ctx, profile, { delay: step * 0.95, startHz: f1, endHz: scaleNote(profile, 4), dur: profile.decay * 1.15, vol: 0.055 });
          break;
        }
        case 'pet_study': {
          playNotes(ctx, profile, [0, 2, 3], step * 0.95, { dur: profile.decay * 0.9, vol: 0.05 });
          break;
        }
        case 'pet_cheer': {
          playNotes(ctx, profile, [0, 2, 4], step * 0.88, { dur: profile.decay * 1.1, vol: 0.065 });
          break;
        }
        case 'pet_celebrate': {
          playNotes(ctx, profile, [0, 2, 4, 5], step * 0.82, { dur: profile.decay * 1.35, vol: 0.075 });
          break;
        }
        case 'quiz_pass': {
          playNotes(ctx, profile, [1, 3, 5], step * 0.8, { dur: profile.decay * 1.1, vol: 0.072 });
          break;
        }
        case 'quiz_miss': {
          const hi = semiToHz(profile.baseHz, 1);
          const lo = semiToHz(profile.baseHz, -5);
          triggerVoice(ctx, profile, { startHz: hi, endHz: lo, waveform: 'sawtooth', filterFreq: 1100, dur: 0.21, vol: 0.058, noOrnament: true });
          triggerVoice(ctx, profile, { delay: 0.09, startHz: lo, endHz: semiToHz(profile.baseHz, -7), waveform: 'triangle', filterFreq: 900, dur: 0.22, vol: 0.048, noOrnament: true });
          break;
        }
        case 'combo': {
          const baseIdx = Math.min(8, combo - 1);
          const f0 = scaleNote(profile, baseIdx);
          const f1 = scaleNote(profile, baseIdx + 2);
          triggerVoice(ctx, profile, { startHz: f0 * 0.92, endHz: f0, dur: 0.16, vol: 0.075 });
          triggerVoice(ctx, profile, { delay: 0.05, startHz: f1, endHz: f1 * 1.02, dur: 0.18, vol: 0.052 });
          break;
        }
        case 'card_flip': {
          triggerNoise(ctx, { dur: 0.055, freq: 2400, type: 'bandpass', q: 1.5, vol: 0.032 });
          triggerVoice(ctx, profile, { delay: 0.015, startHz: scaleNote(profile, 1), endHz: scaleNote(profile, 3), dur: 0.09, vol: 0.045, noOrnament: true });
          break;
        }
        case 'card_slash': {
          const isCrit = Boolean(opts.crit);
          triggerNoise(ctx, { dur: isCrit ? 0.12 : 0.08, freq: isCrit ? 3400 : 2200, type: 'highpass', q: 1.1, vol: isCrit ? 0.068 : 0.048 });
          triggerVoice(ctx, profile, {
            startHz: scaleNote(profile, isCrit ? 5 : 3) * 1.25,
            endHz: scaleNote(profile, isCrit ? 2 : 0),
            waveform: isCrit ? 'sawtooth' : profile.waveform,
            dur: isCrit ? 0.20 : 0.14,
            vol: isCrit ? 0.085 : 0.062
          });
          if (isCrit) {
            triggerVoice(ctx, profile, { delay: 0.055, startHz: scaleNote(profile, 6), endHz: scaleNote(profile, 8), dur: 0.22, vol: 0.065 });
          }
          break;
        }
        case 'wax_stamp': {
          triggerVoice(ctx, profile, { startHz: 148, endHz: 62, waveform: 'sine', filterFreq: 420, dur: 0.17, vol: 0.11, harmMix: 0, noOrnament: true });
          triggerNoise(ctx, { dur: 0.05, freq: 650, type: 'lowpass', q: 1.0, vol: 0.05 });
          triggerVoice(ctx, profile, { delay: 0.085, startHz: scaleNote(profile, 4), endHz: scaleNote(profile, 5), dur: 0.22, vol: 0.052 });
          break;
        }
        case 'gacha_crank': {
          triggerVoice(ctx, profile, { delay: 0.00, startHz: 250, endHz: 270, waveform: 'square', filterFreq: 1600, dur: 0.045, vol: 0.036, harmMix: 0, noOrnament: true });
          triggerVoice(ctx, profile, { delay: 0.09, startHz: 320, endHz: 345, waveform: 'square', filterFreq: 1800, dur: 0.045, vol: 0.036, harmMix: 0, noOrnament: true });
          triggerVoice(ctx, profile, { delay: 0.18, startHz: 410, endHz: 440, waveform: 'square', filterFreq: 2100, dur: 0.055, vol: 0.040, harmMix: 0, noOrnament: true });
          playNotes(ctx, profile, [2, 4, 6], 0.085, { baseDelay: 0.29, dur: 0.24, vol: 0.072 });
          break;
        }
        case 'balatro_mult': {
          const stepIdx = Math.min(7, combo);
          const f0 = scaleNote(profile, stepIdx);
          const f1 = scaleNote(profile, stepIdx + 2);
          triggerVoice(ctx, profile, { startHz: f0 * 0.88, endHz: f0, dur: 0.14, vol: 0.07 });
          triggerVoice(ctx, profile, { delay: 0.055, startHz: f1, endHz: scaleNote(profile, stepIdx + 4), dur: 0.20, vol: 0.068 });
          break;
        }
        case 'tower_shot': {
          triggerVoice(ctx, profile, {
            startHz: scaleNote(profile, 4) * 1.15,
            endHz: scaleNote(profile, 1),
            dur: 0.075,
            vol: 0.045,
            noOrnament: true
          });
          break;
        }
        case 'victory': {
          playNotes(ctx, profile, [0, 2, 4, 5, 7], Math.max(0.065, step * 0.88), { dur: 0.26, vol: 0.08 });
          break;
        }
        case 'defeat': {
          const n0 = semiToHz(profile.baseHz, 3);
          const n1 = semiToHz(profile.baseHz, 0);
          const n2 = semiToHz(profile.baseHz, -5);
          triggerVoice(ctx, profile, { delay: 0.00, startHz: n0, endHz: n0 * 0.96, waveform: 'triangle', filterFreq: 1400, dur: 0.16, vol: 0.058, noOrnament: true });
          triggerVoice(ctx, profile, { delay: 0.13, startHz: n1, endHz: n1 * 0.94, waveform: 'triangle', filterFreq: 1100, dur: 0.18, vol: 0.055, noOrnament: true });
          triggerVoice(ctx, profile, { delay: 0.27, startHz: n2, endHz: n2 * 0.85, waveform: 'sawtooth', filterFreq: 850, dur: 0.28, vol: 0.052, noOrnament: true });
          break;
        }
        default: {
          playNotes(ctx, profile, [0, 2], step, { dur: 0.16, vol: 0.055 });
          break;
        }
      }
    } catch (_) {}
  }

  function previewPet(petId) {
    if (muted) return;
    try {
      const ctx = unlock();
      if (!ctx) return;
      const profile = getProfile(petId);
      const step = Math.max(0.06, (profile.tempoMs || 80) / 1000);
      playNotes(ctx, profile, [0, 2, 4], step, { dur: (profile.decay || 0.18) * 1.15, vol: 0.07 });
    } catch (_) {}
  }

  function isMuted() {
    return Boolean(muted);
  }

  function setMuted(nextMuted) {
    muted = Boolean(nextMuted);
    syncMuteTargets();
    try {
      window.dispatchEvent(new CustomEvent('qimo:audio-mute-changed', { detail: { muted } }));
    } catch (_) {}
    if (!muted) {
      unlock();
      play('ui_click');
    }
    return muted;
  }

  function toggleMute() {
    return setMuted(!muted);
  }

  function mountMuteButton() {
    const bar = document.getElementById('topbar');
    if (!bar) return;
    let btn = document.getElementById('audio-mute-btn');
    if (!btn) {
      btn = document.createElement('button');
      btn.id = 'audio-mute-btn';
      btn.className = 'audio-mute-btn';
      btn.type = 'button';
      const end = bar.querySelector('.bar-end') || bar;
      const themeBtn = document.getElementById('theme');
      if (themeBtn && themeBtn.parentElement === end) {
        end.insertBefore(btn, themeBtn);
      } else {
        end.append(btn);
      }
    }
    if (!btn.dataset.audioWired) {
      btn.dataset.audioWired = '1';
      btn.addEventListener('click', () => {
        toggleMute();
      });
    }
    syncMuteTargets();
  }

  function bindGestureUnlock() {
    if (gestureBound) return;
    gestureBound = true;
    const onceUnlock = () => {
      if (!muted) unlock();
      window.removeEventListener('pointerdown', onceUnlock, true);
      window.removeEventListener('keydown', onceUnlock, true);
      window.removeEventListener('click', onceUnlock, true);
    };
    window.addEventListener('pointerdown', onceUnlock, { capture: true, passive: true });
    window.addEventListener('keydown', onceUnlock, { capture: true, passive: true });
    window.addEventListener('click', onceUnlock, { capture: true, passive: true });
  }

  window.__QIMO_AUDIO__ = {
    play,
    previewPet,
    isMuted,
    setMuted,
    toggleMute,
    unlock,
    getProfile
  };

  bindGestureUnlock();
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', mountMuteButton, { once: true });
  } else {
    mountMuteButton();
  }
})();
"""
