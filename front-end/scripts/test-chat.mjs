import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import test from 'node:test'
import ts from 'typescript'

// 使用现有 TypeScript 编译器加载同一份源码；仅替换 Vite 在构建时注入的环境值。
const source = (await readFile(new URL('../src/api/chat.ts', import.meta.url), 'utf8'))
  .replace('import.meta.env.VITE_API_BASE_URL', "''")
const { outputText } = ts.transpileModule(source, { compilerOptions: { target: ts.ScriptTarget.ES2022, module: ts.ModuleKind.ES2022 } })
const { streamChat } = await import(`data:text/javascript;base64,${Buffer.from(outputText).toString('base64')}`)
globalThis.localStorage = { getItem: () => 'test-user-token' }
globalThis.sessionStorage = { getItem: () => null }
const messages = [{ role: 'user', content: '问题' }]
const collect = async (options = {}) => {
  let content = ''
  for await (const chunk of streamChat(messages, [], 'deepseek-v4-pro', options)) content += chunk
  return content
}

function responseFrom(text) {
  const bytes = new TextEncoder().encode(text)
  let offset = 0
  return new Response(new ReadableStream({
    pull(controller) {
      // 每次只返回一个字节，覆盖 UTF-8 字符与 SSE 行跨网络分块的情况。
      if (offset < bytes.length) controller.enqueue(bytes.slice(offset, ++offset))
      else controller.close()
    },
  }), { headers: { 'content-type': 'text/event-stream' } })
}

test('模型、模式、认证与取消信号传递，推理和回答分开解析', async (t) => {
  let request
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    request = { url, ...options }
    return responseFrom(': keepalive\r\ndata:{"r":"分析问题"}\r\n\r\ndata: {"c":"你好🌍"}\n\ndata: [DONE]\n\n')
  })
  const controller = new AbortController()
  let reasoning = ''
  assert.equal(await collect({ mode: 'deep', signal: controller.signal, onReasoning: text => { reasoning += text } }), '你好🌍')
  assert.equal(reasoning, '分析问题')
  assert.equal(request.url, '/api/v1/chat/completions')
  assert.equal(request.headers.Authorization, 'Bearer test-user-token')
  assert.equal(request.signal, controller.signal)
  assert.equal(JSON.parse(request.body).model, 'deepseek-v4-pro')
  assert.equal(JSON.parse(request.body).mode, 'deep')
})

test('HTTP 配置错误直接显示，禁止切换模拟回复', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => new Response(JSON.stringify({ message: '请配置 DEEPSEEK_API_KEY' }), { status: 503 }))
  await assert.rejects(collect(), /DEEPSEEK_API_KEY/)
})

test('流中供应商错误直接显示', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => responseFrom('data: {"e":"DeepSeek 账户余额不足"}\n\n'))
  await assert.rejects(collect(), /余额不足/)
})

test('缺少 DONE 的截断连接不能显示为成功', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => responseFrom('data: {"c":"半段回答"}\n\n'))
  await assert.rejects(collect(), /提前中断/)
})

test('网络错误不生成模拟答案', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => { throw new TypeError('Failed to fetch') })
  await assert.rejects(collect(), /Failed to fetch/)
})

test('取消请求传递 AbortError', async (t) => {
  t.mock.method(globalThis, 'fetch', async (_url, { signal }) => {
    signal.throwIfAborted()
  })
  const controller = new AbortController()
  controller.abort()
  await assert.rejects(collect({ signal: controller.signal }), { name: 'AbortError' })
})

test('非 SSE 的响应明确报错', async (t) => {
  t.mock.method(globalThis, 'fetch', async () => new Response('<html>proxy page</html>', { headers: { 'content-type': 'text/html' } }))
  await assert.rejects(collect(), /未返回流式响应/)
})
