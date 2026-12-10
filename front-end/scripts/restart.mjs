// 杀掉占用指定端口的进程，再启动 Vite dev server
// 用法：npm run dev（默认行为，自动清理冲突端口）
// 注意：必须直接调用 vite 二进制，不要再 spawn `npm run dev`，否则会递归调用本脚本
import { spawn } from 'node:child_process'

const PORT = Number(process.env.DEV_PORT ?? 5173)

console.log(`▶ 清理端口 ${PORT} ...`)
await import('./kill-port.mjs')

// 等待端口完全释放
await new Promise((r) => setTimeout(r, 800))

console.log(`▶ 启动 dev server ...\n`)
// 直接调用 vite 二进制（来自 node_modules/.bin），避免 npm run dev 递归
const isWindows = process.platform === 'win32'
const viteCmd = isWindows ? 'node_modules\\.bin\\vite.cmd' : 'node_modules/.bin/vite'

const child = spawn(viteCmd, [], {
  stdio: 'inherit',
  shell: true,
  env: process.env,
})

const forward = (signal) => child.kill(signal)
process.on('SIGINT', () => forward('SIGINT'))
process.on('SIGTERM', () => forward('SIGTERM'))

child.on('exit', (code) => process.exit(code ?? 0))
