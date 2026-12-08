// 通用手推平台车，用同一映射对齐轮子、底盘和推杆。
function project([along, across, height = 0]) {
  const x = 62 + along * 0.91 + across * 0.56
  const y = 174 - along * 0.27 + across * 0.53 - height
  return [Math.round(x * 10) / 10, Math.round(y * 10) / 10]
}

function face(points, fill) {
  return `<polygon points="${points.map(point => project(point).join(',')).join(' ')}" fill="${fill}"/>`
}

function wheel(along, across) {
  const [x, y] = project([along, across, 9])
  return `<circle cx="${x}" cy="${y}" r="9" fill="#344761"/>`
}

const wheels = [
  wheel(45, 10),
  wheel(140, 10),
  wheel(45, 73),
  wheel(140, 73),
]
const platform = [
  face([[28, 2, 21], [28, 78, 21], [28, 78, 13], [28, 2, 13]], '#648291'),
  face([[28, 78, 21], [158, 78, 21], [158, 78, 13], [28, 78, 13]], '#4d6f80'),
  face([[28, 2, 21], [158, 2, 21], [158, 78, 21], [28, 78, 21]], '#a8c4c6'),
]
const handleBase = project([37, 42, 21]).join(',')
const gripCenter = project([12, 42, 90])
const [gripX, gripY] = gripCenter
const handlePath = [
  `M${handleBase} L${gripCenter.join(',')}`,
  `M${gripX - 16},${gripY + 4} L${gripX + 16},${gripY - 4}`,
].join(' ')

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="300" height="180" viewBox="40 78 250 150" role="img" aria-labelledby="title">
  <title id="title">手推平台车示意图</title>
  <ellipse cx="168" cy="193" rx="108" ry="21" fill="#ebf1f6"/>
  <g id="wheels">
    ${wheels.join('\n    ')}
  </g>
  <g id="platform">
    ${platform.join('\n    ')}
  </g>
  <path id="handle" d="${handlePath}" fill="none" stroke="#344761" stroke-width="6" stroke-linecap="round"/>
</svg>`

process.stdout.write(svg + '\n')
