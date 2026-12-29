// Kopya referanslar: Demodefelek test 05b3213. Oyun sayfası yüklenmez.
const effects = {
  ratchet: ['Çark tıkı', 66, .20, ['wood',0,483,7,1], ['bolt',9,812,4,.37]],
  hit: ['Doğru harf', 234, .96, ['brass',0,817,50,1]],
  miss: ['Yanlış harf', 240, .96, ['buzz',0,330,150,1]],
  win: ['Doğru cevap ve tur zaferi', 398, .96, ['brass',0,736,81,1], ['brass',92,741,70,.52]],
  wrong: ['Yanlış cevap', 318, .96, ['buzz',0,128,246,1]],
}

const soundBuffers = new Map()

function studioSample(context, key, variant) {
  const rate = context.sampleRate
  const cacheKey = [rate, key, variant].join('/')
  if (soundBuffers.has(cacheKey)) return soundBuffers.get(cacheKey)
  const [, length, peak, ...impulses] = effects[key]
  const buffer = context.createBuffer(1, Math.ceil(rate * length / 1000), rate)
  const pcm = buffer.getChannelData(0)
  let seed = 7531 + variant * 103
  const pitch = [1, .937, 1.052, .976, 1.027][variant]
  for (const [material, delay, hz, decay, volume] of impulses) {
    const offset = Math.round(delay * rate / 1000)
    const width = decay / 1000
    let air = 0
    let phase = 0
    for (let i = offset; i < pcm.length; i++) {
      const t = (i - offset) / rate
      const u = t / width
      seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
      air += (seed / 2147483648 - 1 - air) * Math.min(.65, 10200 / rate)
      const a = Math.PI * 2 * hz * pitch * t
      let sample
      if (material === 'brass') {
        // A single felt mallet with uneven partials and a softly beating rim.
        sample = (Math.sin(a) + .25 * Math.sin(1.008 * a + .13)) * Math.exp(-u)
          + (.34 * Math.sin(2.68 * a) + .12 * Math.sin(4.14 * a)) * Math.exp(-2.8 * u)
          + .25 * air * Math.exp(-350 * t)
      } else if (material === 'buzz' || material === 'drop') {
        // A reed vibrating against a stop. Bankruptcy loses tension and drops in pitch.
        if (u > 1.5) break
        const falling = material === 'drop'
        const speed = falling ? .48 + .52 * Math.exp(-2.2 * u) : 1 + .009 * Math.sin(48 * t)
        phase += Math.PI * 2 * hz * speed / rate
        const reed = Math.sin(phase) + .28 * Math.sin(phase * 2 + .09) + .16 * Math.sin(phase * 3)
        const gate = Math.min(1, 95 * t) * Math.exp(-Math.max(0, u - .82) * 8)
        sample = gate * Math.tanh((falling ? 1.4 : 2.5) * reed + .10 * air)
        sample *= falling ? Math.exp(-.75 * u) : .84 + .16 * Math.sin(2 * Math.PI * 50 * t)
      } else if (material === 'brush') {
        if (u >= 1) break
        sample = 2.4 * air * Math.sin(Math.PI * u)
      } else {
        if (u > 7) break
        const metal = material === 'bolt'
        sample = Math.exp(-u) * (.67 * Math.sin(a) + .31 * Math.sin((metal ? 2.52 : 1.59) * a))
          + Math.exp(-2.7 * u) * ((metal ? 1.53 : .96) * air + .20 * Math.sin(3.24 * a))
      }
      pcm[i] += sample * volume * Math.min(1, t * 800)
    }
  }
  // Non-feedback early reflections, no continuous noise or long reverb tails.
  let highest = 0
  const left = Math.round(rate * .019)
  const right = Math.round(rate * .033)
  const back = Math.round(rate * .057)
  for (let i = pcm.length - 1; i >= 0; i--) {
    if (i >= left) pcm[i] += .097 * pcm[i-left]
    if (i >= right) pcm[i] -= .070 * pcm[i-right]
    if (i >= back) pcm[i] += .035 * pcm[i-back]
    pcm[i] *= Math.min(1, (pcm.length - i - 1) / (.015 * rate))
    highest = Math.max(highest, Math.abs(pcm[i]))
  }
  const scale = peak / Math.max(.001, highest)
  for (let i=0; i<pcm.length; i++) pcm[i] *= scale
  soundBuffers.set(cacheKey, buffer)
  return buffer
}

// Oyundaki 5 saniyelik, sıfırdan 20. indekse giden örnek bir dönüş.
// Aynı açı, kübik yavaşlama, aralık süzgeci ve beş tık varyasyonu.
function wheel(context) {
  const rate = context.sampleRate
  const travel = 5 * 360 + 52.5
  const result = context.createBuffer(1, rate * 5, rate)
  let last = -Infinity, tick = 0
  for (let a = 15; a < travel; a += 15) {
    const ms = (1 - Math.cbrt(1 - a / travel)) * 5000
    if (ms - last < 100) continue
    last = ms
    const click = studioSample(context, 'ratchet', tick++ % 5).getChannelData(0)
    result.getChannelData(0).set(click, Math.round(rate * ms / 1000))
  }
  return result
}

// Tek seferlik, bağımsız efektler. Gürültü ve titreşimler her dinlemede aynı.
const duration = {wood: 170, water: 232, latch: 211, static: 219,
  plate: 610, confetti: 482, lid: 404, motor: 431}

function design(context, name) {
  const rate = context.sampleRate
  const buffer = context.createBuffer(1, Math.round(duration[name] * rate / 1000), rate)
  const out = buffer.getChannelData(0)
  let seed = 49153 + duration[name]
  const noise = () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return seed / 2147483648 - 1
  }
  const tau = 2 * Math.PI
  const {sin, exp, min, max, tanh} = Math
  let air = 0, dust = 0, phase = 0
  for (let i = 0; i < out.length; i++) {
    const t = i / rate, w = tau * t
    const n = noise()
    air += .17 * (n - air)
    dust += .044 * (air - dust)
    let v
    switch (name) {
      case 'wood':
        v = (.72 * sin(w * 546) + .28 * sin(w * 1350)) * exp(-38*t)
          + (.48 * sin(w * 2100) + air) * exp(-135*t)
        break
      case 'water':
        phase += tau * (465 + 655 * (1 - exp(-22*t))) / rate
        v = sin(phase) * (1 - exp(-105*t)) * exp(-25*t) + air * .11 * exp(-60*t)
        break
      case 'latch': {
        const u = max(0, t - .044)
        v = (.48 * sin(w * 735) + air) * exp(-115*t)
          + (u ? .87 * sin(tau * u * 247) + .41 * sin(tau * u * 978) + 1.6 * air : 0)
            * min(1, u * 980) * exp(-39*u)
        break
      }
      case 'static':
        v = (air - dust) * (.78 + .22 * sin(w * 64)) * sin(Math.PI * i/out.length) ** 1.3
          * (.9 - .52 * t / (out.length/rate))
        break
      case 'plate':
        v = (.75 * sin(w * 513) + .24 * sin(w * 519)) * exp(-7.8*t)
          + (.38 * sin(w * 1226) + .26 * sin(w * 1853)) * exp(-14*t)
          + .34 * air * exp(-65*t)
        break
      case 'confetti':
        phase += tau * (155 + 480 * exp(-90*t))/rate
        v = (.74 * sin(phase) + air) * exp(-44*t) + .72 * (air - dust) * exp(-8*t)
        break
      case 'lid': {
        const u = max(0, t - .063)
        v = (.7 * sin(w * 144) + .43 * sin(w * 276) + 2 * dust) * exp(-17*t)
          + 1.9 * air * exp(-105*t)
          + min(1,u*900) * (.36 * sin(tau * 620 * u) + air) * exp(-32*u)
        break
      }
      case 'motor':
        phase += tau * (65 + 345 * exp(-6*t)) / rate
        v = tanh(1.5 * sin(phase) + .65 * sin(3*phase) + .32 * air)
          * min(1, t*42) * (1 - i/out.length) ** .77
        break
    }
    out[i] = v * min(1,t*580,(out.length-1-i)/(.014*rate))
  }
  if (name === 'confetti') {
    // Kısa, düzensiz kâğıt çıtırtıları
    for (let k = 0; k < 52; k++) {
      const offset = Math.floor(rate*(.035 + (noise()+1)*.184))
      const level = (.34 + .21 * noise()) * (1 - offset/out.length)
      for (let i=0; i < rate * .013; i++) {
        const u = i / rate
        out[offset+i] += level * noise() * min(1,u*2600) * exp(-420*u)
      }
    }
  }
  for (let i=0; i < out.length; i++) out[i] *= .5
  return buffer
}

export function render(context, id) {
  if (id === 'wheel') return wheel(context)
  if (Object.hasOwn(effects, id)) return studioSample(context, id, 0)
  return design(context, id)
}
