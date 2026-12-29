import {render} from './sentez.js?v=tum3'

const $ = selector => document.querySelector(selector)
const $$ = selector => document.querySelectorAll(selector)
const icon = id => '<svg aria-hidden="true" class="i"><use href="#' + id + '"/></svg>'
const buttons = new Map()
const buffers = new Map()
const selections = []
const Audio = window.AudioContext || window.webkitAudioContext
const Offline = window.OfflineAudioContext || window.webkitOfflineAudioContext
let data, decoder, context, master, active, notifyTimer
let position = 0

function notify(text) {
  clearTimeout(notifyTimer)
  $('#notify').textContent = text
  notifyTimer = setTimeout(() => { $('#notify').textContent = '' }, 2600)
}

// Source buffers are decoded independently from the live playback device.
function prepare(clip) {
  if (buffers.has(clip.id)) return buffers.get(clip.id)
  const promise = (async () => {
    decoder ??= new Offline(1, 1, 48000)
    if (!clip.file) return render(decoder, clip.id, clip.ms)
    const response = await fetch(clip.file)
    if (!response.ok) throw Error(clip.file)
    return decoder.decodeAudioData(await response.arrayBuffer())
  })()
  buffers.set(clip.id, promise)
  promise.then(buffer => {
    const canvas = buttons.get(clip.id).querySelector('canvas')
    if (canvas) waveform(canvas, buffer)
  }).catch(() => buffers.delete(clip.id))
  return promise
}

function waveform(canvas, buffer) {
  const values = buffer.getChannelData(0)
  const pen = canvas.getContext('2d')
  const bars = []
  for (let x=0; x<48; x++) {
    const start = Math.floor(values.length * x/48)
    const end = Math.floor(values.length * (x+1)/48)
    let sum = 0
    for (let i=start; i<end; i++) sum += values[i] ** 2
    bars.push(Math.sqrt(sum/(end-start)))
  }
  const top = Math.max(1e-8, ...bars)
  pen.clearRect(0, 0, canvas.width, canvas.height)
  pen.lineWidth = 5
  pen.lineCap = 'round'
  pen.strokeStyle = getComputedStyle(canvas).color
  bars.forEach((v,i) => {
    const h = Math.max(.15, 37 * (v/top) ** .53)
    pen.beginPath()
    pen.moveTo(4+i*8, 40-h)
    pen.lineTo(4+i*8, 40+h)
    pen.stroke()
  })
}

function volume() {
  const slider = $('#level'), value = Number(slider.value)
  slider.style.setProperty('--level', value + '%')
  $('#percent').textContent = '%' + value
  $('.volume use').setAttribute('href', value ? '#volume' : '#mute')
  if (!master) return
  if (active?.source) {
    master.gain.setTargetAtTime(value/100, context.currentTime, .006)
  } else {
    // An idle audio graph may defer a ramp until the next transient.
    master.gain.cancelScheduledValues(0)
    master.gain.value = value / 100
  }
}

function finish() {
  if (!active) return
  cancelAnimationFrame(position)
  const {button} = active
  button.classList.remove('busy', 'playing')
  button.querySelector('use').setAttribute('href', '#play')
  button.setAttribute('aria-label', button.dataset.label)
  button.style.removeProperty('--progress')
  $('#halt').disabled = true
  $('#playing').textContent = ''
  active = null
}

function stop() {
  if (active?.source) {
    const now = context.currentTime
    const g = active.gain.gain
    g.cancelScheduledValues(now)
    g.setValueAtTime(g.value,now)
    g.linearRampToValueAtTime(0, now + .005)
    active.source.stop(now + .006)
  }
  finish()
}

async function audition(clip, button) {
  const same = active?.button === button
  stop()
  if (same) return
  if (Number($('#level').value) === 0) {
    notify('Dinleme sesi sıfırda. Üst çubuktan sesi açabilirsin.')
    return
  }
  const request = active = {button}
  button.classList.add('busy')
  button.querySelector('use').setAttribute('href', '#stop')
  button.setAttribute('aria-label', 'Durdur · ' + clip.name)
  $('#halt').disabled = false
  try {
    if (!context || context.state === 'closed') {
      context = new Audio()
      master = context.createGain()
      master.gain.value = Number($('#level').value)/100
      master.connect(context.destination)
    }
    // Resume in the user gesture. A later click or Stop invalidates pending work.
    const [,buffer] = await Promise.all([context.resume(), prepare(clip)])
    if (active !== request) return
    const source = context.createBufferSource()
    const gain = context.createGain()
    source.buffer = buffer
    gain.gain.value = 10 ** (clip.gain / 20)
    source.connect(gain).connect(master)
    Object.assign(request, {source, gain})
    source.onended = () => {
      source.disconnect()
      gain.disconnect()
      if (active === request) finish()
    }
    const when = context.currentTime + .009
    master.gain.setValueAtTime(Number($('#level').value)/100, when)
    source.start(when)
    button.classList.remove('busy')
    button.classList.add('playing')
    $('#playing').textContent = clip.name + ' çalıyor'
    const frame = () => {
      if (active !== request) return
      const t = Math.min(1, Math.max(0,(context.currentTime - when)/buffer.duration))
      button.style.setProperty('--progress', (t*100).toFixed(2)+'%')
      if (t < 1) position = requestAnimationFrame(frame)
    }
    frame()
  } catch {
    if (active !== request) return
    finish()
    notify('Ses açılamadı. Bağlantıyı ve tarayıcının ses iznini kontrol et.')
  }
}

function player(clip, event) {
  const button = document.createElement('button')
  button.type = 'button'
  button.className = event ? 'listen' : 'fixed'
  button.id = 'listen-' + clip.id
  const label = event || clip.event
  button.dataset.label = 'Dinle · ' + (label ? label + ' · ' : '') + clip.name
  button.setAttribute('aria-label', button.dataset.label)
  button.innerHTML = event
    ? '<span class="disc">' + icon('play') + '</span><span class="wave"><canvas width="384" height="80" aria-hidden="true"></canvas></span><small>' + (clip.ms === 5000 ? '5 sn' : clip.ms + ' ms') + '</small>'
    : icon('play') + '<span>' + (label ? '<small>' + label + '</small>' : '') + clip.name + '</span>'
  button.addEventListener('click', () => audition(clip, button))
  buttons.set(clip.id, button)
  return button
}

function choose(index, item, row) {
  const picked = selections[index] === item ? null : item
  if (picked?.off) stop()
  selections[index] = picked
  row.querySelectorAll('.pick').forEach(button => {
    const selected = button.id === 'pick-' + picked?.id
    button.setAttribute('aria-pressed', String(selected))
    button.parentNode.classList.toggle('chosen', selected)
  })
  const count = selections.filter(Boolean).length
  $('#count').textContent = count + ' / ' + data.rows.length + ' seçildi'
  $$('.meter i').forEach((el,i) => el.classList.toggle('filled', !!selections[i]))
  $('#copy-btn').disabled = $('#copy-detail').disabled = count === 0
}

function buildRow(row, index) {
  const section = document.createElement('section')
  section.className = row.options.length > 3 ? 'row wide' : 'row'
  section.dataset.group = row.group
  section.setAttribute('aria-labelledby','event-' + index)
  section.innerHTML = '<div class="explain"><h2 id="event-' + index + '">' + row.event +
    '</h2><p>' + row.info + '</p></div>'
  const off = { id: 'off-' + row.key, name: 'Kapalı kalsın', off: true }
  for (const item of [...row.options, off]) {
    const cell = document.createElement('div')
    cell.className = item.off ? 'option off' : 'option'
    const button = document.createElement('button')
    button.type = 'button'
    button.className = 'pick'
    button.id = 'pick-' + item.id
    button.setAttribute('aria-pressed','false')
    button.setAttribute('aria-label', row.event + ' · ' + description(item))
    const check = '<span class="check">' + icon('ok') + '</span>'
    button.innerHTML = item.off
      ? '<span class="quiet">' + icon('mute') + check + '</span>' + item.name
      : '<span class="name"><b>' + item.code + '</b>' + item.name + '</span>' + check
    button.addEventListener('click', () => choose(index, item, section))
    cell.append(button)
    if (!item.off) cell.append(player(item, row.event))
    section.append(cell)
  }
  $('#mixer').append(section)
  const preset = [...row.options, off].find(item => item.id === row.selected)
  if (preset) choose(index, preset, section)
}

function description(item) {
  if (!item) return 'Seçilmedi'
  return item.off ? item.name : item.code + ' · ' + item.name
}

function summary() {
  return ['Demodefelek · Ses seçimleri', ...data.rows.map(({event},i) =>
    event + ' — ' + description(selections[i])
  )].join('\n')
}

function review(manual=false) {
  if (!data) return
  stop()
  $('#summary').value = summary()
  $('#copy-info').textContent = manual
    ? 'Otomatik kopyalama engellendi. Aşağıdaki seçili metni kopyala.'
    : 'Tercihlerin yalnızca sayfa açıkken tutulur. Özeti kopyalayıp sohbete yapıştır.'
  if (!$('#choices').open) $('#choices').showModal()
  if (manual) {
    $('#summary').focus()
    $('#summary').select()
    $('#summary').setSelectionRange(0,$('#summary').value.length)
  }
}
async function copy() {
  try {
    await navigator.clipboard.writeText(summary())
    $('#choices').close()
    notify('Özet kopyalandı. Sohbete yapıştırabilirsin.')
  } catch {
    review(true)
  }
}

async function init() {
  $('#level').addEventListener('input', volume)
  volume()
  $('#halt').addEventListener('click', stop)
  document.addEventListener('keydown', ev => { if (ev.key === 'Escape') stop() })
  document.addEventListener('visibilitychange', () => { if (document.hidden) stop() })
  window.addEventListener('pagehide', stop)
  $$('.close').forEach(btn => btn.addEventListener('click', () => btn.closest('dialog').close()))
  $('#sources').addEventListener('click', () => {stop(); $('#docs').showModal()})
  $('#review').addEventListener('click', () => review())
  $('#copy-btn').addEventListener('click', copy)
  $('#copy-detail').addEventListener('click',copy)
  $('#copy-detail').disabled = true
  const response = await fetch('./ek-sesler.json?v=tum3')
  if (!response.ok) throw Error('manifest')
  data = await response.json()
  $('#mixer').replaceChildren()
  data.rows.forEach(buildRow)
  for (const ref of data.refs) {
    $('#refs').append(player(ref))
  }
  for (const ref of data.rows.flatMap(row=>row.options)) {
    if (ref.url) {
      const li = document.createElement('li')
      li.innerHTML = '<a target="_blank" rel="noopener noreferrer" href="' + ref.url + '">' +
        ref.name + ' · ' + ref.author + ' ↗</a>'
      $('#credits').append(li)
    }
  }
  $('#show-refs').addEventListener('click', () => {
    const bank = $('#fixed-bank')
    if (active?.button.classList.contains('fixed')) stop()
    bank.hidden = !bank.hidden
    $('#show-refs').setAttribute('aria-expanded', String(!bank.hidden))
  })
  $$('.filters button').forEach(btn => btn.addEventListener('click', () => {
    stop()
    $$('.filters button').forEach(item => item.setAttribute('aria-pressed', String(btn === item)))
    $$('.row').forEach(row => {
      row.hidden = !!btn.dataset.group && btn.dataset.group !== row.dataset.group
    })
  }))
  if (Offline && Audio) {
    for (const clip of [...data.rows.flatMap(row=>row.options), ...data.refs]) prepare(clip)
  } else {
    notify('Bu tarayıcı ses çalamıyor. Güncel bir tarayıcıyla tekrar aç.')
  }
}
init().catch(() => { $('#mixer').textContent = 'Ses listesi yüklenemedi. Bağlantını kontrol edip sayfayı yenile.' })
