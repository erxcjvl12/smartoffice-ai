<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useDocumentStore } from '../../stores/document'
import { useUiStore } from '../../stores/ui'
import FileIcon from '../../components/document/FileIcon.vue'
import UiIcon from '../../components/UiIcon.vue'

const route = useRoute()
const router = useRouter()
const doc = useDocumentStore()
const ui = useUiStore()

const activeChapter = ref('summary')

onMounted(() => {
  const id = route.params.id as string
  if (id) doc.selectDoc(id)
})

const current = computed(() => doc.currentDoc)

const outline = [
  { id: 'summary', title: '摘要', icon: 'summarize' },
  { id: 'c1', title: '1. 引言', icon: 'looks_one' },
  { id: 'c2', title: '2. 合同条款', icon: 'looks_two' },
  { id: 'c3', title: '3. 付款方式', icon: 'looks_3' },
  { id: 'c4', title: '4. 双方权利义务', icon: 'looks_4' },
  { id: 'c5', title: '5. 违约责任', icon: 'looks_5' },
  { id: 'c6', title: '6. 附则', icon: 'looks_6' },
]

const content = computed(() => {
  if (!current.value) return ''
  if (activeChapter.value === 'summary') {
    return '本采购合同由甲方（采购方）与乙方（供应方）于 2026 年 7 月签订，主要约定采购产品的名称、规格、数量、价款及交付方式。合同总金额为人民币 1,200,000 元，分三期支付：合同签订后支付 30% 预付款，验收合格后支付 65% 货款，剩余 5% 作为质保金。\n\n合同明确了双方在质量标准、交付时间、知识产权保护、保密义务及违约责任等方面的权利与义务。'
  }
  return '本章节详细描述了相关条款的具体内容，包括但不限于：\n\n1. 标的物明细与规格参数\n2. 交付时间节点与验收标准\n3. 质量保证期限与售后承诺\n4. 知识产权归属与使用范围\n5. 争议解决方式与适用法律\n\n如需进一步解释，可点击右下角"问答"按钮向 AI 提问。'
})
</script>

<template>
  <div v-if="current" class="detail">
    <aside class="outline">
      <header>
        <h3>文档大纲</h3>
        <span class="pages">{{ current.pages || 0 }} 页</span>
      </header>
      <nav>
        <button
          v-for="o in outline"
          :key="o.id"
          class="chapter"
          :class="{ active: activeChapter === o.id }"
          @click="activeChapter = o.id"
        >
          <UiIcon :name="o.icon" :size="16" />
          <span>{{ o.title }}</span>
        </button>
      </nav>
      <div class="related">
        <h4>关联文档</h4>
        <div class="related-list">
          <div class="related-item">
            <FileIcon type="pdf" :size="18" />
            <span>采购合同模板 v2.pdf</span>
          </div>
          <div class="related-item">
            <FileIcon type="doc" :size="18" />
            <span>补充协议.docx</span>
          </div>
        </div>
      </div>
    </aside>

    <section class="content-pane">
      <header class="content-head">
        <div class="title-row">
          <FileIcon :type="current.type" :size="32" />
          <div>
            <h1>{{ current.name }}</h1>
            <p>共 {{ current.pages || 0 }} 页 · {{ current.segments || 0 }} 个段落</p>
          </div>
        </div>
        <div class="head-actions">
          <button class="action-btn">
            <UiIcon name="zoom_out" :size="16" />
          </button>
          <button class="action-btn">
            <UiIcon name="zoom_in" :size="16" />
          </button>
          <button class="action-btn">
            <UiIcon name="fullscreen" :size="16" />
          </button>
        </div>
      </header>
      <article class="content">
        <p v-for="(p, i) in content.split('\n\n')" :key="i">{{ p }}</p>
      </article>
    </section>

    <aside class="info-pane">
      <div class="info-card">
        <FileIcon :type="current.type" :size="48" />
        <h3>{{ current.name }}</h3>
        <ul class="info-list">
          <li><span>类型</span><strong>{{ current.type.toUpperCase() }}</strong></li>
          <li><span>大小</span><strong>{{ current.size }}</strong></li>
          <li v-if="current.pages"><span>页数</span><strong>{{ current.pages }}</strong></li>
          <li v-if="current.segments"><span>段数</span><strong>{{ current.segments }}</strong></li>
          <li><span>上传时间</span><strong>{{ current.uploadedAt }}</strong></li>
        </ul>
      </div>
      <div class="actions">
        <button class="btn-primary" @click="router.push({ name: 'document-qa', params: { id: current.id } })">
          <UiIcon name="forum" :size="16" />
          <span>问答</span>
        </button>
        <button class="btn-ghost">
          <UiIcon name="download" :size="16" />
          <span>下载</span>
        </button>
        <button class="btn-ghost">
          <UiIcon name="share" :size="16" />
          <span>分享</span>
        </button>
        <button class="btn-ghost danger">
          <UiIcon name="delete" :size="16" />
          <span>删除</span>
        </button>
      </div>
    </aside>
  </div>

  <div v-else class="not-found">
    <UiIcon name="error" :size="48" />
    <h2>文档不存在</h2>
    <button class="btn-primary" @click="router.push({ name: 'document-library' })">
      返回文档库
    </button>
  </div>
</template>

<style scoped>
.detail {
  display: grid;
  grid-template-columns: 240px 1fr 280px;
  height: 100%;
  background: var(--bg-page);
  overflow: hidden;
}

.outline {
  border-right: 1px solid var(--border-base);
  background: var(--bg-card);
  overflow-y: auto;
  padding: 20px 12px;
  display: flex;
  flex-direction: column;
}

.outline header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 8px 12px;
  border-bottom: 1px solid var(--border-base);
  margin-bottom: 8px;
}

.outline h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.pages {
  font-size: 12px;
  color: var(--text-disabled);
}

.outline nav {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.chapter {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--text-secondary);
  text-align: left;
  transition: all 200ms;
}

.chapter:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.chapter.active {
  background: var(--bg-brand-soft);
  color: var(--brand-primary);
}

.related {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid var(--border-base);
}

.related h4 {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  margin: 0 8px 8px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.related-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.related-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 200ms;
}

.related-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.content-pane {
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.content-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 32px;
  border-bottom: 1px solid var(--border-base);
  background: var(--bg-card);
}

.title-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.title-row h1 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 2px;
}

.title-row p {
  font-size: 12px;
  color: var(--text-secondary);
  margin: 0;
}

.head-actions {
  display: flex;
  gap: 4px;
}

.action-btn {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  transition: all 200ms;
}

.action-btn:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.content {
  flex: 1;
  overflow-y: auto;
  padding: 32px 64px;
  background: var(--bg-page);
  font-size: 14px;
  line-height: 1.8;
  color: var(--text-primary);
}

.content p {
  margin: 0 0 16px;
}

.info-pane {
  border-left: 1px solid var(--border-base);
  background: var(--bg-card);
  overflow-y: auto;
  padding: 24px 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.info-card {
  text-align: center;
  padding: 24px 16px;
  background: var(--bg-page);
  border-radius: var(--radius-lg);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.info-card h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  word-break: break-all;
}

.info-list {
  list-style: none;
  padding: 0;
  margin: 8px 0 0;
  width: 100%;
}

.info-list li {
  display: flex;
  justify-content: space-between;
  padding: 6px 0;
  border-bottom: 1px solid var(--border-base);
  font-size: 12px;
}

.info-list li:last-child { border-bottom: none; }
.info-list span { color: var(--text-secondary); }
.info-list strong { color: var(--text-primary); font-weight: 500; }

.actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.btn-primary,
.btn-ghost {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 10px 16px;
  border-radius: var(--radius-lg);
  font-size: 13px;
  font-weight: 500;
  transition: all 200ms;
}

.btn-primary {
  background: var(--brand-gradient);
  color: #FFFFFF;
  box-shadow: 0 2px 8px rgba(99, 102, 241, 0.3);
}

.btn-primary:hover { background: var(--brand-gradient-hover); }

.btn-ghost {
  background: var(--bg-page);
  color: var(--text-primary);
  border: 1px solid var(--border-base);
}

.btn-ghost:hover { background: var(--bg-hover); }

.btn-ghost.danger {
  color: var(--text-error);
}

.btn-ghost.danger:hover {
  background: rgba(239, 68, 68, 0.12);
  border-color: var(--text-error);
}

.not-found {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  gap: 16px;
  color: var(--text-disabled);
}

.not-found h2 {
  font-size: 18px;
  color: var(--text-primary);
  margin: 0;
}

@media (max-width: 1024px) {
  .detail { grid-template-columns: 1fr; }
  .outline, .info-pane { display: none; }
  .content { padding: 24px; }
}
</style>
