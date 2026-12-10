<script setup lang="ts">
import { computed } from 'vue'
import type { Message } from '../stores/chat'
import UiIcon from './UiIcon.vue'
import { formatBytes } from '../api/documents'

const props = defineProps<{ message: Message }>()

const time = computed(() => {
  const d = new Date(props.message.createdAt)
  return d.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
})

/** 附件状态文案 */
function statusLabel(s: string | undefined): string {
  if (s === 'ready') return '已解析'
  if (s === 'processing') return '解析中'
  if (s === 'failed') return '失败'
  return s || ''
}
</script>

<template>
  <div class="user-msg">
    <div class="bubble">
      <!-- 附件（Kimi 文档） -->
      <div v-if="message.attachments?.length" class="attachments">
        <div
          v-for="a in message.attachments"
          :key="a.kimi_file_id"
          class="attachment"
          :class="a.status"
        >
          <UiIcon name="description" :size="16" />
          <div class="meta">
            <div class="name">{{ a.filename }}</div>
            <div class="sub">{{ formatBytes(a.size) }} · {{ statusLabel(a.status) }}</div>
          </div>
        </div>
      </div>

      <p v-if="message.content" class="text">{{ message.content }}</p>

      <div v-if="message.images?.length" class="images">
        <img v-for="(img, i) in message.images" :key="i" :src="img" :alt="`image-${i}`" />
      </div>
      <div v-if="message.file" class="file">
        <UiIcon name="description" :size="20" />
        <div>
          <div class="file-name">{{ message.file.name }}</div>
          <div class="file-size">{{ message.file.size }}</div>
        </div>
      </div>
    </div>
    <time class="time">{{ time }}</time>
  </div>
</template>

<style scoped>
.user-msg {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  width: 100%;
  gap: 4px;
  animation: fadeInUp var(--dur-slow) var(--ease-out);
}

.bubble {
  max-width: 70%;
  padding: 12px var(--space-4);
  background: var(--user-bubble);
  border-radius: 12px 12px 4px 12px;
  box-shadow: var(--shadow-message);
  color: var(--user-bubble-text);
}

.text {
  margin: 0;
  font-size: var(--fs-body);
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-word;
}

/* ===== 附件列表 ===== */
.attachments {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  margin-bottom: 8px;
}

.attachment {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
  background: rgba(255, 255, 255, 0.15);
  border-radius: 8px;
  font-size: 12px;
  max-width: 280px;
  min-width: 0;
}

.attachment :deep(.material-symbols-outlined) {
  color: var(--user-bubble-text);
  flex: none;
}

.attachment.ready {
  background: rgba(255, 255, 255, 0.22);
}

.attachment.processing {
  background: rgba(255, 255, 255, 0.1);
  border: 1px dashed rgba(255, 255, 255, 0.4);
}

.attachment.failed {
  background: rgba(255, 100, 100, 0.3);
}

.meta {
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.name {
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 200px;
}

.sub {
  font-size: 10px;
  opacity: 0.85;
}

.images {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-2);
  margin-top: var(--space-2);
}

.images img {
  max-width: 200px;
  border-radius: var(--radius-md);
  object-fit: cover;
}

.file {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: 8px var(--space-3);
  background: rgba(255, 255, 255, 0.1);
  border-radius: var(--radius-md);
  margin-top: var(--space-2);
}

.file :deep(.material-symbols-outlined) {
  color: var(--user-bubble-text);
}

.file-name {
  font-size: var(--fs-body);
  font-weight: 500;
}

.file-size {
  font-size: var(--fs-body-sm);
  opacity: 0.8;
}

.time {
  font-size: var(--fs-body-sm);
  color: var(--text-disabled);
}

@media (max-width: 768px) {
  .bubble {
    max-width: 85%;
  }
}
</style>

