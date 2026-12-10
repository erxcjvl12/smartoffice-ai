// 杀掉占用指定端口的进程（Windows / macOS / Linux 通用）
// 用法：node scripts/kill-port.mjs [port]
// 默认端口 5173，可通过参数或环境变量 DEV_PORT 自定义
import { exec } from 'node:child_process'
import { promisify } from 'node:util'

const execAsync = promisify(exec)

const argPort = process.argv[2] ? Number(process.argv[2]) : undefined
const PORT = argPort ?? Number(process.env.DEV_PORT ?? 5173)

if (!Number.isInteger(PORT) || PORT < 1 || PORT > 65535) {
  console.error(`✗ 无效端口: ${PORT}`)
  process.exit(1)
}

async function killPortWindows(port) {
  const { stdout } = await execAsync(`netstat -ano | findstr :${port}`).catch(() => ({ stdout: '' }))
  const pids = [
    ...new Set(
      stdout
        .split(/\r?\n/)
        .filter((line) => line.includes('LISTENING'))
        .map((line) => line.trim().split(/\s+/).pop())
        .filter((pid) => pid && /^\d+$/.test(pid))
    ),
  ]
  return pids
}

async function killPortUnix(port) {
  const { stdout } = await execAsync(`lsof -ti tcp:${port}`).catch(() => ({ stdout: '' }))
  return stdout.split(/\s+/).filter(Boolean)
}

async function killPort(port) {
  const pids = process.platform === 'win32' ? await killPortWindows(port) : await killPortUnix(port)
  if (pids.length === 0) {
    console.log(`✓ 端口 ${port} 空闲，无需清理`)
    return
  }
  for (const pid of pids) {
    const cmd = process.platform === 'win32' ? `taskkill /PID ${pid} /F` : `kill -9 ${pid}`
    try {
      await execAsync(cmd)
      console.log(`✓ 已结束占用进程 PID=${pid}`)
    } catch (e) {
      console.warn(`✗ 结束 PID=${pid} 失败: ${e.message.trim()}`)
    }
  }
}

await killPort(PORT)
