<script setup lang="ts">
/**
 * FloatModal 演示页
 * 展示悬浮弹窗的标准用法
 */
import { ref } from 'vue'
import FloatModal from '../components/FloatModal.vue'

const showBasic = ref(false)
const showCustom = ref(false)
const showForm = ref(false)
const showLong = ref(false)

const formData = ref({ name: '', email: '' })
</script>

<template>
  <div class="min-h-screen bg-slate-950 p-8 text-slate-100">
    <div class="mx-auto max-w-3xl">
      <h1 class="mb-2 text-3xl font-bold">FloatModal 演示</h1>
      <p class="mb-8 text-slate-400">解决内容穿透（穿模）问题的悬浮弹窗组件</p>

      <div class="grid gap-4 sm:grid-cols-2">
        <button
          class="rounded-xl border border-slate-700 bg-slate-900 p-6 text-left transition-colors hover:border-indigo-500"
          @click="showBasic = true"
        >
          <h3 class="mb-2 text-lg font-semibold">基础用法</h3>
          <p class="text-sm text-slate-400">最简弹窗，标题 + 内容</p>
        </button>

        <button
          class="rounded-xl border border-slate-700 bg-slate-900 p-6 text-left transition-colors hover:border-indigo-500"
          @click="showCustom = true"
        >
          <h3 class="mb-2 text-lg font-semibold">自定义头部</h3>
          <p class="text-sm text-slate-400">使用 header 插槽</p>
        </button>

        <button
          class="rounded-xl border border-slate-700 bg-slate-900 p-6 text-left transition-colors hover:border-indigo-500"
          @click="showForm = true"
        >
          <h3 class="mb-2 text-lg font-semibold">表单弹窗</h3>
          <p class="text-sm text-slate-400">使用 footer 插槽</p>
        </button>

        <button
          class="rounded-xl border border-slate-700 bg-slate-900 p-6 text-left transition-colors hover:border-indigo-500"
          @click="showLong = true"
        >
          <h3 class="mb-2 text-lg font-semibold">长内容滚动</h3>
          <p class="text-sm text-slate-400">内容超出 max-h 时自动滚动</p>
        </button>
      </div>

      <!-- 1) 基础用法 -->
      <FloatModal v-model:open="showBasic" title="基础弹窗" size="md">
        <p>这是一个最简的弹窗示例。</p>
        <p class="mt-3">点击遮罩、按 Esc 或点右上角 × 都可以关闭。</p>
      </FloatModal>

      <!-- 2) 自定义头部 -->
      <FloatModal v-model:open="showCustom" size="lg">
        <template #header>
          <div class="flex items-center gap-3">
            <div class="grid h-10 w-10 place-items-center rounded-full bg-indigo-500/20 text-indigo-400">
              <svg xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" viewBox="0 0 20 20" fill="currentColor">
                <path d="M10 2a6 6 0 00-6 6v3.586l-.707.707A1 1 0 004 14h12a1 1 0 00.707-1.707L16 11.586V8a6 6 0 00-6-6z" />
                <path d="M10 18a3 3 0 01-3-3h6a3 3 0 01-3 3z" />
              </svg>
            </div>
            <div>
              <h3 class="text-lg font-semibold text-slate-100">通知</h3>
              <p class="text-xs text-slate-400">您有 3 条新消息</p>
            </div>
          </div>
        </template>

        <ul class="space-y-3">
          <li v-for="i in 3" :key="i" class="rounded-lg border border-slate-700 p-3 text-sm">
            第 {{ i }} 条消息内容
          </li>
        </ul>
      </FloatModal>

      <!-- 3) 表单弹窗 -->
      <FloatModal v-model:open="showForm" title="新建项目" size="md">
        <form @submit.prevent="showForm = false" class="space-y-4">
          <div>
            <label class="mb-1 block text-sm text-slate-300">项目名称</label>
            <input
              v-model="formData.name"
              type="text"
              class="w-full rounded-md border border-slate-700 bg-slate-800 px-3 py-2 text-slate-100 outline-none focus:border-indigo-500"
              placeholder="请输入"
            />
          </div>
          <div>
            <label class="mb-1 block text-sm text-slate-300">邮箱</label>
            <input
              v-model="formData.email"
              type="email"
              class="w-full rounded-md border border-slate-700 bg-slate-800 px-3 py-2 text-slate-100 outline-none focus:border-indigo-500"
              placeholder="you@example.com"
            />
          </div>
        </form>
        <template #footer>
          <button
            type="button"
            class="rounded-md border border-slate-700 px-4 py-2 text-slate-300 hover:bg-slate-800"
            @click="showForm = false"
          >
            取消
          </button>
          <button
            type="button"
            class="rounded-md bg-indigo-600 px-4 py-2 text-white hover:bg-indigo-500"
            @click="showForm = false"
          >
            确认
          </button>
        </template>
      </FloatModal>

      <!-- 4) 长内容滚动 -->
      <FloatModal v-model:open="showLong" title="服务条款" size="lg">
        <div class="space-y-3 text-sm">
          <p v-for="i in 30" :key="i">
            第 {{ i }} 段：本协议是用户与 SmartOffice AI 之间关于使用本服务所订立的协议。
            请仔细阅读本协议中各条款，尤其是免除或者限制责任的条款以及适用法律和争议解决条款。
          </p>
        </div>
        <template #footer>
          <button
            type="button"
            class="rounded-md bg-indigo-600 px-4 py-2 text-white hover:bg-indigo-500"
            @click="showLong = false"
          >
            我已阅读
          </button>
        </template>
      </FloatModal>
    </div>
  </div>
</template>
