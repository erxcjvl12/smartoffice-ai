<script setup lang="ts">
import { useDocumentStore } from '../stores/document'
import { useChatStore } from '../stores/chat'
import { useUiStore } from '../stores/ui'
import UiIcon from './UiIcon.vue'

const doc = useDocumentStore()
const chat = useChatStore()
const ui = useUiStore()

const recentImages = [
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=abstract%20business%20chart%20dark%20style&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=modern%20team%20meeting%20illustration&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=product%20launch%20stage%20lighting&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=document%20icon%20minimal%20dark&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=AI%20brain%20illustration%20glowing&image_size=square',
  'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=cybersecurity%20shield%20illustration&image_size=square',
]

const quickActions = [
  { icon: 'auto_awesome', label: '总结' },
  { icon: 'translate', label: '翻译' },
  { icon: 'code', label: '写代码' },
  { icon: 'draw', label: '绘图' },
  { icon: 'article', label: '写周报' },
  { icon: 'quiz', label: '解释' },
]

function fireAction(label: string): void {
  ui.pushToast(`已执行快捷指令：${label}`, 'info')
}
</script>

<template>
  <aside v-if="ui.rightPanelOpen" class="right-panel">
    <header class="panel-header">
      <h3>功能面板</h3>
      <button class="close-btn" aria-label="关闭面板" @click="ui.setRightPanel(false)">
        <UiIcon name="close" :size="16" />
      </button>
    </header>

    <section class="current-doc">
      <h4>当前文档</h4>
      <div v-if="doc.currentDoc" class="doc-card">
        <div class="doc-icon">
          <UiIcon name="description" :size="24" />
        </div>
        <div class="doc-info">
          <div class="doc-name">{{ doc.currentDoc.name }}</div>
          <div class="doc-meta">
            <div class="progress">
              <div class="bar" :style="{ width: '100%' }"></div>
            </div>
            <span>已解析 · {{ doc.currentDoc.segments ?? 0 }} 片段</span>
          </div>
          <div class="doc-actions">
            <button class="link-btn">查看</button>
            <button class="icon-btn" aria-label="关闭文档" @click="doc.selectDoc('')">
              <UiIcon name="close" :size="14" />
            </button>
          </div>
        </div>
      </div>
      <div v-else class="doc-empty">暂无关联文档</div>
    </section>

    <section class="recent-images">
      <h4>最近图片</h4>
      <div class="image-grid">
        <div v-for="(img, idx) in recentImages" :key="idx" class="thumb">
          <img :src="img" :alt="`image-${idx}`" />
        </div>
      </div>
    </section>

    <section class="stats">
      <div class="divider"></div>
      <h4>会话统计</h4>
      <div class="stat-row">
        <span>消息数</span>
        <strong>{{ chat.currentSession?.messages.length ?? 0 }}</strong>
      </div>
      <div class="stat-row">
        <span>模式</span>
        <span class="mode-tag" :class="`mode-${chat.mode}`">
          <UiIcon :name="chat.mode === 'quick' ? 'bolt' : 'search'" :size="12" />
          {{ chat.mode === 'quick' ? '快速' : '深度' }}
        </span>
      </div>
      <div class="stat-row">
        <span>Token 消耗</span>
        <strong>1,247</strong>
      </div>
      <div class="stat-row">
        <span>本次费用</span>
        <strong>¥ 0.03</strong>
      </div>
    </section>

    <section class="quick-actions">
      <div class="divider"></div>
      <h4>快捷指令</h4>
      <div class="action-grid">
        <button
          v-for="a in quickActions"
          :key="a.label"
          class="action-chip"
          @click="fireAction(a.label)"
        >
          <UiIcon :name="a.icon" :size="14" />
          <span>{{ a.label }}</span>
        </button>
      </div>
    </section>
  </aside>
  <button v-else class="reopen" aria-label="打开右侧面板" @click="ui.setRightPanel(true)">
    <UiIcon name="chevron_left" :size="20" />
  </button>
</template>

<style scoped>
.right-panel {
  position: fixed;
  top: var(--header-height);
  right: 0;
  width: var(--right-panel-width);
  bottom: 0;
  background: var(--bg-page);
  border-left: 1px solid var(--border-base);
  z-index: var(--z-panel);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.panel-header {
  position: sticky;
  top: 0;
  z-index: 1;
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 48px;
  padding: 0 var(--space-4);
  background: var(--bg-page);
  border-bottom: 1px solid var(--border-base);
}

.panel-header h3 {
  font-size: var(--fs-body);
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.close-btn {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-sm);
  color: var(--text-secondary);
  transition: background var(--dur-fast), color var(--dur-fast);
}

.close-btn:hover {
  background: var(--bg-hover);
  color: var(--text-error);
}

section {
  padding: var(--space-4);
}

section h4 {
  font-size: var(--fs-body-sm);
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin: 0 0 var(--space-2);
}

.current-doc .doc-card {
  display: flex;
  gap: var(--space-3);
  padding: var(--space-4);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
}

.doc-icon {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  background: var(--bg-brand-soft);
  border-radius: var(--radius-md);
  color: var(--brand-primary);
  flex: none;
}

.doc-info {
  flex: 1;
  min-width: 0;
}

.doc-name {
  font-size: var(--fs-body);
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.doc-meta {
  margin-top: var(--space-2);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.progress {
  width: 100%;
  height: 4px;
  background: var(--bg-hover);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.bar {
  height: 100%;
  background: var(--brand-primary);
  border-radius: var(--radius-full);
}

.doc-meta span {
  font-size: var(--fs-body-sm);
  color: var(--text-secondary);
}

.doc-actions {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  margin-top: var(--space-2);
}

.link-btn {
  color: var(--brand-primary);
  font-size: var(--fs-body-sm);
  font-weight: 500;
}

.link-btn:hover {
  text-decoration: underline;
}

.doc-actions .icon-btn {
  width: 24px;
  height: 24px;
  display: grid;
  place-items: center;
  color: var(--text-secondary);
  border-radius: var(--radius-sm);
  transition: background var(--dur-fast);
}

.doc-actions .icon-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.doc-empty {
  padding: var(--space-6) 0;
  text-align: center;
  color: var(--text-disabled);
  font-size: var(--fs-body-sm);
}

.image-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}

.thumb {
  position: relative;
  aspect-ratio: 1;
  border-radius: var(--radius-md);
  overflow: hidden;
  cursor: pointer;
  border: 2px solid transparent;
  transition: border-color var(--dur-fast), transform var(--dur-fast);
}

.thumb:hover {
  border-color: var(--brand-primary);
  transform: scale(1.05);
}

.thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.divider {
  height: 1px;
  background: var(--border-base);
  margin: var(--space-4) 0 0;
}

.stats {
  padding-top: 0;
}

.stat-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 4px 0;
  font-size: var(--fs-body-sm);
  color: var(--text-secondary);
}

.stat-row strong {
  font-weight: 500;
  color: var(--text-primary);
}

.mode-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: var(--fs-body-sm);
  padding: 2px 8px;
  border-radius: var(--radius-sm);
}

.mode-quick {
  background: var(--color-quick-bg);
  color: var(--color-quick);
}

.mode-deep {
  background: var(--color-deep-bg);
  color: var(--color-deep);
}

.quick-actions {
  padding-top: 0;
}

.action-grid {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}

.action-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 6px var(--space-3);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: var(--fs-body-sm);
  transition: background var(--dur-fast), border-color var(--dur-fast), color var(--dur-fast);
}

.action-chip:hover {
  background: var(--bg-hover);
  border-color: var(--brand-primary);
  color: var(--text-primary);
}

.reopen {
  position: fixed;
  right: 0;
  top: 50%;
  transform: translateY(-50%);
  width: 28px;
  height: 48px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-right: 0;
  border-radius: var(--radius-md) 0 0 var(--radius-md);
  color: var(--text-secondary);
  display: grid;
  place-items: center;
  z-index: var(--z-panel);
  transition: background var(--dur-fast), color var(--dur-fast);
}

.reopen:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}
</style>
