// Oyun ve önceki iki ses paneliyle aynı ham örnekler.
const effects = {
  chime: ['Yumuşak çan', 234, .39, ['brass',0,668,45,1]],
  badge: ['Tok vuruş', 195, .43, ['wood',0,273,21,.62], ['wood',57,407,20,.81]],
  glint: ['Kadife tık', 204, .42, ['wood',0,377,21,.81], ['brass',12,891,33,.29]],
  brake: ['Ortak duruş', 172, .88, ['wood',0,246,24,1], ['bolt',4,769,11,.55]],
  steal: ['Rakipten 300', 214, .74, ['brush',0,485,87,1], ['bolt',92,315,18,.78]],
  free: ['Serbest harf', 195, .59, ['brass',0,1063,34,1]],
  again: ['Tekrar çevir', 222, .66, ['wood',0,283,16,.84], ['wood',93,304,24,1]],
  stop: ['Çark duruşu', 147, .73, ['bolt',0,224,23,1], ['wood',21,378,13,.41]],
  score: ['Puan kazanma', 252, .74, ['wood',0,336,12,.68], ['brass',22,693,52,1]],
  warning: ['Son beş saniye', 85, .30, ['wood',0,705,10,1]],
  timeout: ['Süre doldu', 280, .63, ['buzz',0,207,67,1], ['buzz',119,207,71,.94]],
  ratchet: ['Çark tıkı', 66, .20, ['wood',0,483,7,1], ['bolt',9,812,4,.37]],
  hit: ['Doğru harf', 234, .96, ['brass',0,817,50,1]],
  miss: ['Yanlış harf', 240, .96, ['buzz',0,330,150,1]],
  win: ['Doğru cevap ve tur zaferi', 398, .96, ['brass',0,736,81,1], ['brass',92,741,70,.52]],
  wrong: ['Yanlış cevap', 318, .96, ['buzz',0,128,246,1]],
}

effects.reveal = ['Sunucu harf açtı', ...effects.hit.slice(1)]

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

// A ve B için kısa, tek seferlik efektler. Seslerin kendi rastgelelik kaynağı var.
// Hepsi mono. Zamanlar saniye, frekanslar Hz. Melodi veya dış kayıt kullanılmaz.
function extra(context, id, ms) {
  const rate = context.sampleRate
  const buffer = context.createBuffer(1, Math.round(rate * ms / 1000), rate)
  const samples = buffer.getChannelData(0)
  const { PI, sin, exp, min, max, tanh, abs } = Math
  const tau = 2 * PI
  let seed = 29873 + ms
  function random() {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return seed / 2147483648 - 1
  }

  // Short contacts, decaying modes of one object and moving air.
  const times = {
    drawer: [.002,.024,.049,.112,.143,.152,.161],
    ratchetUp: [.001,.081,.144,.193,.232,.263,.288],
    sparkle: [.001,.012,.031,.042,.046,.062,.085,.11,.139,.18],
  }
  const contacts = (times[id] || []).map((time,j) => {
    const tone = id === 'drawer' ? 1560 : id === 'sparkle' ? 2600 : 880
    return {time, hz:tone * (1 + random()*.32), weight:.77 + .22*random()}
  })
  let low = 0, mid = 0, high = 0, phase = 0, rough = 0
  for (let i = 0; i < samples.length; i++) {
    const t = i / rate, x = i / samples.length, raw = random()
    low += (raw-low)*.042
    mid += (raw-mid)*.20
    high += (raw-high)*.60
    if (i % 83 === 0) rough = random()
    const hiss = high-mid, body = mid-low
    const strike = (hz, decay, at=0) => t < at ? 0 :
      sin(tau*hz*(t-at))*exp(-(t-at)/decay)
    const burst = (at, decay) => t < at ? 0 : exp(-(t-at)/decay)
    const bump = (at, width) => exp(-(((t-at)/width)**2))
    const sweep = hz => {
      phase += tau * hz / rate
      return sin(phase)
    }
    let v = 0
    switch (id) {
      case 'felt': // A padded wheel brake, air tail
        v = (.55*strike(169,.027)+.22*strike(344,.019)+2*low*burst(0,.029))
           + (body+.65*low) * bump(.048,.033) * (1+.25*rough)
        break
      case 'slide': // Short sliding bolt hitting the end stop
        v = .22*strike(1325,.009)+.25*body*bump(.038,.02)
          + .37*strike(649,.018,.062)+.21*strike(2121,.012,.062)
          + .25*strike(475,.015,.079)+hiss*(burst(0,.009)+burst(.062,.014))
        break
      case 'coin': // Thin metal spinning on a table
        v = (.56*strike(1670,.085)+.28*strike(2711,.061)+.19*strike(4272,.043))
          * (.75+.25*sin(tau*(31*t+51*t*t))) + .6*hiss*burst(0,.018)
          + .11*strike(1670,.032,.153)
        break
      case 'punch': {
        const s = sweep(111+305*exp(-45*t))
        v = tanh(1.6*s+.58*sin(phase*2.02)+.62*body)*burst(0,.053)
          + .64*hiss*burst(0,.012) + .4*strike(347,.043)
        break
      }
      case 'pop': {
        const s = sweep(370+985*(1-exp(-34*t)))
        v = (s+.18*sin(phase*2.1))*(1-exp(-135*t))*burst(0,.028)
          + .38*body*burst(0,.009)
        break
      }
      case 'peel': // Paper fibres under tension
        v = (.29*hiss+.99*body+low) * (.32+.36*abs(rough)) *
          (bump(.054,.025)+bump(.10,.053)) * (.33+.67*abs(sin(tau*(31*t+96*t*t))))
          + .57*mid*burst(.167,.013) + .4*body*burst(.049,.008)
        break
      case 'drawer':
        v = .96*body*bump(.078,.052)+.62*strike(142,.046,.147)
          + .48*strike(327,.018,.146)+1.1*mid*burst(.147,.024)
        for (const c of contacts) v += c.weight*.18*strike(c.hz,.016,c.time)
        break
      case 'beam': {
        const s = sweep(1120 - 860*Math.sin(x*PI/1.6))
        v = (.54*s+.23*sin(phase*1.53)+.52*body) * sin(PI*x)**1.7
        break
      }
      case 'rewind':
        v = (2*body+.46*hiss+.32*sweep(248+1533*x*x)) * x**1.43
          * (.84+.16*sin(tau*(16*t+51*t*t))) * min(1,(1-x)*11)
        break
      case 'ratchetUp':
        for (const c of contacts) {
          v += c.weight*(.47*strike(c.hz,.006,c.time)+.25*strike(452,.009,c.time)
            + .55*mid*burst(c.time,.007))
        }
        break
      case 'stamp':
        v = .7*strike(225,.021)+.36*strike(533,.012)
          + (1.15*body+.27*hiss)*burst(0,.020)
          + .24*strike(419,.016,.046) + .52*mid*burst(.046,.016)
        break
      case 'sparkle': // Unpitched scattered glass fragments
        v = .42*hiss*bump(.057,.04)
        for (const c of contacts) {
          v += .27*c.weight*strike(c.hz,.024,c.time)*exp(-t/.15)
        }
        break
      case 'card':
        v = .55*strike(351,.033,.058) + 1.22*mid*bump(.057,.009)
          + (.55*body+.38*hiss)*(bump(.038,.027)+1.2*bump(.125,.033))
        break
      case 'spring': {
        const s = sweep(1220-760*(1-exp(-66*t)))
        v = (.48*s+.2*sin(phase*2.65)+.41*mid) * burst(0,.024)
          + .32*strike(738,.012,.052)+.6*body*burst(.052,.01)
        break
      }
      case 'clock':
        v = .31*strike(1549,.011)+.26*strike(3118,.008)
          + .85*hiss*burst(0,.009)+.18*strike(1240,.012,.019)
        break
      case 'pulse':
        v = (.72*sweep(273+93*exp(-39*t))+.17*sin(phase*2)+.18*low)
          * (1-exp(-110*t))*burst(0,.042)
        break
      case 'fade':
        v = tanh(1.3*sweep(175+531*exp(-7.5*t))+.34*sin(phase*3.03)+.23*body)
          * (1-exp(-120*t))*(1-x)**1.36
        break
      case 'door':
        v = 1.15*body*bump(.037,.03)+.45*strike(653,.012,.069)
          + .86*strike(121,.048,.081)+.5*strike(252,.031,.081)
          + 2.4*low*burst(.081,.058)+.93*mid*burst(.081,.025)
          + .18*strike(612,.02,.139)
        break
      default: throw new Error('Bilinmeyen efekt: ' + id)
    }
    samples[i] = .76*tanh(v*1.35)*min(1,t*530,(samples.length-1-i)/(.014*rate))
  }
  return buffer
}

// Five seconds, including the slow final half-sector. Every new option
// uses isolated contacts and silent gaps. No sustained friction layer.
function softSpin(context, id) {
  const rate = context.sampleRate
  const buffer = context.createBuffer(1, rate * 5, rate)
  const out = buffer.getChannelData(0)
  const travel = 1852.5
  const wood = id === 'oak'
  const felt = id === 'pad'
  const spacing = wood ? .118 : felt ? .142 : .178
  let last = -1, count = 0, seed = 5427
  for (let angle = 15; angle < travel; angle += 15) {
    const start = 5 * (1 - Math.cbrt(1 - angle / travel))
    if (start - last < spacing) continue
    last = start
    const offset = Math.round(start * rate)
    const pitch = [1, .95, 1.04, .975, 1.02][count++ % 5]
    const weight = (.58 + .42 * Math.min(1, start / .75)) * (1 - .24 * start / 5)
    let air = 0, soft = 0
    for (let j = 0; j < .078 * rate && j + offset < out.length; j++) {
      const t = j / rate
      const u = 2 * Math.PI * pitch * t
      seed = (Math.imul(1664525, seed) + 1013904223) >>> 0
      air += .105 * (seed / 2147483648 - 1 - air)
      soft += .11 * (air - soft)
      let v
      if (wood) {
        v = (.85*Math.sin(u*319)+.38*Math.sin(u*528)+1.7*soft)*Math.exp(-115*t)
          + .25*Math.sin(u*858)*Math.exp(-190*t)
      } else if (felt) {
        v = (.57*Math.sin(u*206)+.24*Math.sin(u*381)+4.4*soft)*Math.exp(-93*t)
      } else {
        const a = Math.max(0, t - .027)
        v = (.73*Math.sin(u*512)+.25*Math.sin(u*810)+2*soft)*Math.exp(-155*t)
          + .36*Math.sin(2*Math.PI*305*pitch*a)*Math.exp(-112*a)*Math.min(1,a*510)
      }
      const attack = Math.min(1, t/.004)
      out[offset+j] = .22 * weight * v * attack * attack * (3 - 2*attack) * Math.min(1,(.078-t)/.009)
    }
  }
  return buffer
}

export function render(context, id, ms) {
  if (['oak','pad','pawl'].includes(id)) return softSpin(context, id)
  if (id === 'wheel') return wheel(context)
  if (Object.hasOwn(effects, id)) return studioSample(context, id, 0)
  if (Object.hasOwn(duration, id)) return design(context, id)
  return extra(context, id, ms)
}
