<script setup lang="ts">
import { ref } from 'vue'
import { useChatStore } from '../stores/chat'
import { useUiStore } from '../stores/ui'
import UiIcon from './UiIcon.vue'
import { useRouter } from 'vue-router'

const chat = useChatStore()
const ui = useUiStore()
const router = useRouter()

const search = ref('')
const contextMenu = ref<{ x: number; y: number; sessionId: string } | null>(null)

const GROUP_LABELS = chat.GROUP_LABELS

function newSession(): void {
  const id = chat.createSession('新对话')
  ui.pushToast('已创建新对话', 'success')
  router.push({ name: 'chat' })
  void id
}

function selectSession(id: string): void {
  chat.selectSession(id)
  router.push({ name: 'chat' })
}

function formatTime(iso: string): string {
  const date = new Date(iso)
  const now = new Date()
  const diffMin = Math.floor((now.getTime() - date.getTime()) / 60000)
  if (diffMin < 1) return '刚刚'
  if (diffMin < 60) return `${diffMin} 分钟前`
  if (diffMin < 60 * 24) return `${Math.floor(diffMin / 60)} 小时前`
  return `${Math.floor(diffMin / 60 / 24)} 天前`
}

function openContextMenu(e: MouseEvent, id: string): void {
  e.preventDefault()
  contextMenu.value = { x: e.clientX, y: e.clientY, sessionId: id }
}

function closeContext(): void {
  contextMenu.value = null
}

function renameSession(): void {
  if (!contextMenu.value) return
  const s = chat.sessions.find(s => s.id === contextMenu.value!.sessionId)
  if (s) {
    const next = prompt('重命名会话', s.title)
    if (next && next.trim()) chat.renameSession(s.id, next.trim())
  }
  closeContext()
}

function togglePin(): void {
  if (!contextMenu.value) return
  chat.togglePin(contextMenu.value.sessionId)
  closeContext()
}

function deleteSession(): void {
  if (!contextMenu.value) return
  if (confirm('确定删除此会话？此操作不可恢复。')) {
    chat.deleteSession(contextMenu.value.sessionId)
    ui.pushToast('会话已删除', 'success')
  }
  closeContext()
}

function deleteSessionById(id: string): void {
  if (confirm('确定删除此会话？此操作不可恢复。')) {
    chat.deleteSession(id)
    ui.pushToast('会话已删除', 'success')
  }
}

function goTo(name: string): void {
  router.push({ name })
}
</script>

<template>
  <aside class="sidebar" :class="{ open: ui.sidebarOpen, collapsed: ui.sidebarCollapsed }">
    <div class="brand">
      <div class="brand-logo">
        <span>S</span>
      </div>
      <div class="brand-text">
        <strong>SmartOffice AI</strong>
        <small>智能办公助手</small>
      </div>
    </div>

    <button class="new-chat" @click="newSession">
      <UiIcon name="add" :size="18" />
      <span>新对话</span>
    </button>

    <div class="search-box">
      <UiIcon name="search" :size="16" className="search-icon" />
      <input v-model="search" type="text" placeholder="搜索历史会话..." />
    </div>

    <nav class="sessions" aria-label="会话列表">
      <template v-for="(items, key) in chat.groupedSessions" :key="key">
        <div v-if="items.length" class="group">
          <div class="group-title">{{ GROUP_LABELS[key] }}</div>
          <button
            v-for="s in items.filter(x => !search || x.title.toLowerCase().includes(search.toLowerCase()))"
            :key="s.id"
            class="session-item"
            :class="{ active: chat.currentSessionId === s.id, pinned: s.pinned }"
            @click="selectSession(s.id)"
            @contextmenu="openContextMenu($event, s.id)"
          >
            <UiIcon :name="s.pinned ? 'push_pin' : 'chat_bubble'" :size="16" className="item-icon" />
            <span class="title">{{ s.title }}</span>
            <span class="time">{{ formatTime(s.updatedAt) }}</span>
            <span class="hover-actions">
              <button class="hover-btn" aria-label="编辑" @click.stop="openContextMenu($event, s.id)">
                <UiIcon name="edit" :size="14" />
              </button>
              <button class="hover-btn" aria-label="删除" @click.stop="deleteSessionById(s.id)">
                <UiIcon name="delete" :size="14" />
              </button>
            </span>
          </button>
        </div>
      </template>
    </nav>

    <nav class="bottom-nav" aria-label="功能导航">
      <button @click="goTo('document-library')">
        <UiIcon name="folder" :size="18" /><span>文档库</span>
      </button>
      <button @click="goTo('image-gallery')">
        <UiIcon name="image" :size="18" /><span>图片库</span>
      </button>
      <button @click="goTo('settings-profile')">
        <UiIcon name="settings" :size="18" /><span>设置</span>
      </button>
    </nav>

    <teleport to="body">
      <div v-if="contextMenu" class="context-mask" @click="closeContext" @contextmenu.prevent="closeContext">
        <div class="context-menu" :style="{ top: contextMenu.y + 'px', left: contextMenu.x + 'px' }" @click.stop>
          <button @click="renameSession"><UiIcon name="edit" :size="14" />重命名</button>
          <button @click="togglePin"><UiIcon name="push_pin" :size="14" />置顶 / 取消置顶</button>
          <button @click="goTo('chat')"><UiIcon name="share" :size="14" />分享</button>
          <button class="danger" @click="deleteSession"><UiIcon name="delete" :size="14" />删除</button>
        </div>
      </div>
    </teleport>
  </aside>
</template>

<style scoped>
.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  width: var(--sidebar-width);
  height: 100vh;
  background: var(--bg-page);
  border-right: 1px solid var(--border-base);
  z-index: var(--z-sidebar);
  display: flex;
  flex-direction: column;
  padding: var(--space-4);
  transition: transform var(--dur-mid) var(--ease-in-out);
}

.brand {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-1) var(--space-2);
  margin-bottom: var(--space-4);
}

.brand-logo {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-lg);
  background: var(--brand-gradient);
  display: grid;
  place-items: center;
  color: #FFFFFF;
  font-weight: 700;
  font-size: 18px;
  flex: none;
  box-shadow: 0 2px 6px rgba(99, 102, 241, 0.3);
}

.brand-text strong {
  display: block;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.2;
}

.brand-text small {
  display: block;
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 2px;
}

.new-chat {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-2);
  width: calc(100% - 0px);
  height: 40px;
  margin-bottom: var(--space-4);
  background: var(--brand-gradient);
  color: #FFFFFF;
  border-radius: var(--radius-lg);
  font-size: var(--fs-body);
  font-weight: 500;
  transition: background var(--dur-base), transform var(--dur-fast), box-shadow var(--dur-base);
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3);
}

.new-chat:hover {
  background: var(--brand-gradient-hover);
  transform: translateY(-1px);
  box-shadow: var(--shadow-brand-soft);
}

.new-chat:active {
  transform: scale(0.98);
}

.search-box {
  position: relative;
  margin-bottom: var(--space-4);
}

.search-box :deep(.search-icon) {
  position: absolute;
  left: 12px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-disabled);
}

.search-box input {
  width: 100%;
  height: 36px;
  padding: 0 var(--space-3) 0 36px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  font-size: var(--fs-body-sm);
  color: var(--text-primary);
}

.search-box input::placeholder {
  color: var(--text-disabled);
}

.search-box input:focus {
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.sessions {
  flex: 1;
  overflow-y: auto;
  margin: 0 calc(-1 * var(--space-4));
  padding: 0 var(--space-4);
}

.group + .group {
  margin-top: var(--space-4);
}

.group-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 0 var(--space-2) var(--space-2);
}

.session-item {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-2);
  width: 100%;
  min-height: 48px;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-lg);
  background: transparent;
  color: var(--text-primary);
  font-size: var(--fs-body);
  text-align: left;
  transition: background var(--dur-fast), color var(--dur-fast), padding var(--dur-fast);
}

.session-item:hover {
  background: var(--bg-hover);
}

.session-item:hover .hover-actions {
  opacity: 1;
}

.session-item.active {
  background: var(--bg-selected);
  color: var(--text-primary);
  border-left: 3px solid var(--brand-primary);
  padding-left: calc(var(--space-4) - 3px);
}

.session-item :deep(.item-icon) {
  color: var(--text-secondary);
  flex: none;
}

.session-item.active :deep(.item-icon) {
  color: var(--brand-primary);
}

.title {
  flex: 1;
  min-width: 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.time {
  font-size: var(--fs-body-sm);
  color: var(--text-disabled);
  flex: none;
  margin-left: var(--space-2);
}

.hover-actions {
  position: absolute;
  right: var(--space-3);
  top: 50%;
  transform: translateY(-50%);
  display: flex;
  gap: 4px;
  opacity: 0;
  transition: opacity var(--dur-fast);
  background: linear-gradient(to right, transparent, var(--bg-hover) 30%);
  padding-left: 12px;
}

.session-item.active .hover-actions {
  background: linear-gradient(to right, transparent, var(--bg-selected) 30%);
}

.hover-btn {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  transition: background var(--dur-fast), color var(--dur-fast);
}

.hover-btn:hover {
  background: var(--bg-card);
  color: var(--text-primary);
}

.hover-btn:last-child:hover {
  color: var(--text-error);
}

.bottom-nav {
  margin-top: var(--space-4);
  padding-top: var(--space-4);
  border-top: 1px solid var(--border-base);
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.bottom-nav button {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  width: 100%;
  padding: var(--space-3) var(--space-4);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: var(--fs-body-sm);
  text-align: left;
  transition: background var(--dur-fast), color var(--dur-fast);
}

.bottom-nav button:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.bottom-nav button.router-link-active {
  background: var(--bg-brand-soft);
  color: var(--brand-primary);
}

/* 右键菜单 */
.context-mask {
  position: fixed;
  inset: 0;
  z-index: var(--z-modal);
}

.context-menu {
  position: fixed;
  z-index: calc(var(--z-modal) + 1);
  min-width: 140px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-dropdown);
  padding: var(--space-1);
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.context-menu button {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--fs-body-sm);
  color: var(--text-primary);
  text-align: left;
  transition: background var(--dur-fast);
}

.context-menu button:hover {
  background: var(--bg-hover);
}

.context-menu button.danger {
  color: var(--text-error);
}

/* 移动端 */
@media (max-width: 900px) {
  .sidebar {
    transform: translateX(-100%);
  }
  .sidebar.open {
    transform: translateX(0);
    box-shadow: var(--shadow-modal);
  }
}
</style>
