<script setup lang="ts">
import { ref } from 'vue'
import { useSettingsStore } from '../../stores/settings'
import { useUiStore } from '../../stores/ui'
import UiIcon from '../../components/UiIcon.vue'

const settings = useSettingsStore()
const ui = useUiStore()

const prefs = ref(settings.notifications)
const items = [
  { key: 'pushEnabled', title: '桌面推送', desc: '在浏览器中接收实时通知' },
  { key: 'emailEnabled', title: '邮件通知', desc: '重要更新通过邮件发送' },
  { key: 'desktopEnabled', title: '系统通知', desc: '使用系统级通知 API' },
  { key: 'weeklyReport', title: '每周报告', desc: '每周一发送用量总结' },
  { key: 'productUpdate', title: '产品更新', desc: '新功能与改进通知' },
] as const

function toggle(key: keyof typeof prefs.value): void {
  prefs.value[key] = !prefs.value[key]
  settings.notifications = { ...prefs.value }
  ui.pushToast('通知设置已保存', 'success')
}
</script>

<template>
  <div class="notifications">
    <header class="head">
      <h1>通知设置</h1>
      <p>选择你希望接收的通知类型</p>
    </header>

    <section class="card">
      <h3>通知偏好</h3>
      <div class="list">
        <div v-for="item in items" :key="item.key" class="item">
          <div class="info">
            <strong>{{ item.title }}</strong>
            <p>{{ item.desc }}</p>
          </div>
          <span
            class="switch"
            :class="{ on: prefs[item.key] }"
            @click="toggle(item.key)"
            role="switch"
            :aria-checked="prefs[item.key]"
          >
            <span class="knob"></span>
          </span>
        </div>
      </div>
    </section>

    <section class="card">
      <h3>勿扰模式</h3>
      <p class="card-desc">在指定时间段内静默所有通知</p>
      <div class="dnd">
        <label class="dnd-row">
          <span>开始时间</span>
          <input type="time" value="22:00" />
        </label>
        <label class="dnd-row">
          <span>结束时间</span>
          <input type="time" value="08:00" />
        </label>
      </div>
    </section>
  </div>
</template>

<style scoped>
.notifications {
  max-width: 720px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.head h1 {
  font-size: 22px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.head p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.card {
  padding: 24px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.card h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.card-desc {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0 0 16px;
}

.list {
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid var(--border-base);
  gap: 16px;
}

.item:last-child { border-bottom: none; }

.info strong {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 2px;
}

.info p {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0;
}

.switch {
  position: relative;
  width: 44px;
  height: 24px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  cursor: pointer;
  transition: background 200ms;
  flex: none;
}

.switch.on { background: var(--brand-primary); }

.switch .knob {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 20px;
  height: 20px;
  background: #FFFFFF;
  border-radius: 50%;
  transition: transform 200ms;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.2);
}

.switch.on .knob { transform: translateX(20px); }

.dnd {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-top: 12px;
}

.dnd-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 14px;
  color: var(--text-primary);
}

.dnd-row input {
  padding: 8px 12px;
  background: var(--bg-page);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: 14px;
  font-family: inherit;
}

.dnd-row input:focus {
  outline: none;
  border-color: var(--brand-primary);
}
</style>
