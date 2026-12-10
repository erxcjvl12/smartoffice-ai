import { fileURLToPath, URL } from 'node:url'

import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import vueDevTools from 'vite-plugin-vue-devtools'

// https://vite.dev/config/
export default defineConfig({
  plugins: [
    vue(),
    vueDevTools(),
  ],
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  /**
   * 开发环境代理：把指定路径的请求转发到后端
   * - 避免浏览器 CORS 预检失败导致的 Network Error
   * - 前端只需使用相对路径
   * - 修改后需重启 dev server 才能生效
   */
  server: {
    host: '0.0.0.0',  // 允许局域网访问
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
      },
      // 健康检查路径单独代理（用于前端网络状态指示器）
      '/health': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        secure: false,
      },
    },
  },
})
