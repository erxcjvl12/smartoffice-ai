<script setup lang="ts">
/**
 * 聊天输入框组件
 *
 * 关键改动（对接 Kimi 文档解析）：
 *   - 文档附件选择 → 上传到后端 → 拿到 Kimi file_id
 *   - 附件以 chip 形式显示在输入框上方
 *   - 发送消息时把 Kimi file_id 列表传给 chat store
 */
import { ref, computed, nextTick, watch } from 'vue'
import { useChatStore, type AttachmentRef } from '../stores/chat'
import { useUiStore } from '../stores/ui'
import { useRouter } from 'vue-router'
import UiIcon from './UiIcon.vue'
import { uploadDocument, formatBytes } from '../api/documents'

const chat = useChatStore()
const ui = useUiStore()
const router = useRouter()

const text = ref('')
const textarea = ref<HTMLTextAreaElement | null>(null)
const attachmentsOpen = ref(false)
const imageInput = ref<HTMLInputElement | null>(null)
const docInput = ref<HTMLInputElement | null>(null)

/** 待发送的附件：已上传到 Kimi（status=ready）的可直接发，processing/failed 不发 */
const attachments = ref<AttachmentRef[]>([])
/** 上传中的临时记录（用于显示进度） */
const uploading = ref<Array<{ id: string; name: string; size: number }>>([])

const canSend = computed(
  () => text.value.trim().length > 0 && !chat.streaming && uploading.value.length === 0,
)

function autoGrow(): void {
  if (!textarea.value) return
  textarea.value.style.height = 'auto'
  const max = 168 // 200 - 32 padding
  textarea.value.style.height = Math.min(textarea.value.scrollHeight, max) + 'px'
}

watch(text, () => nextTick(autoGrow))

async function send(): Promise<void> {
  const content = text.value.trim()
  if (!content) return
  const pendingAttachments = attachments.value.slice()
  text.value = ''
  attachments.value = []
  await nextTick()
  autoGrow()
  if (!chat.currentSession) {
    chat.createSession()
    await router.push({ name: 'chat' })
  }
  await chat.streamReply(content, pendingAttachments)
}

function handleKeydown(e: KeyboardEvent): void {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault()
    void send()
  }
}

/**
 * 选择文档：上传到后端 → 解析 → 加到附件列表
 */
async function onDocPicked(e: Event): Promise<void> {
  const target = e.target as HTMLInputElement
  const files = target.files
  if (!files || files.length === 0) return
  attachmentsOpen.value = false

  for (const file of Array.from(files)) {
    const tempId = 'u-' + Date.now() + '-' + Math.random().toString(36).slice(2, 6)
    uploading.value.push({ id: tempId, name: file.name, size: file.size })
    try {
      const doc = await uploadDocument(file)
      // 仅 status=ready 的可以随消息发送
      attachments.value.push({
        kimi_file_id: doc.kimi_file_id,
        filename: doc.filename,
        size: doc.file_size,
        type: doc.file_type,
        status: doc.status,
        ext: doc.file_ext,
      })
      const tip =
        doc.status === 'ready'
          ? `已附加：${doc.filename}（${formatBytes(doc.file_size)}）`
          : `已上传：${doc.filename}（解析中，可继续输入）`
      ui.pushToast(tip, doc.status === 'ready' ? 'success' : 'info')
    } catch (e: any) {
      ui.pushToast(`上传失败：${file.name} - ${e?.message || e}`, 'error')
    } finally {
      uploading.value = uploading.value.filter(u => u.id !== tempId)
    }
  }

  // 重置 input 以便下次再选同一文件
  target.value = ''
}

function removeAttachment(idx: number): void {
  attachments.value.splice(idx, 1)
}

/** 触发文件选择 */
function pickFile(type: 'image' | 'doc'): void {
  attachmentsOpen.value = false
  if (type === 'image') {
    imageInput.value?.click()
  } else {
    docInput.value?.click()
  }
}

function onImagePicked(e: Event): void {
  // 图片功能保持提示，不阻塞
  const target = e.target as HTMLInputElement
  const files = target.files
  if (files && files[0]) {
    ui.pushToast('图片理解功能开发中，敬请期待', 'info')
  }
  target.value = ''
}

/** 进入语音输入 */
function goVoiceInput(): void {
  void router.push({ name: 'voice' })
}

// 点击外部关闭附件弹窗
const composerRoot = ref<HTMLElement | null>(null)
function onDocClick(e: MouseEvent): void {
  if (!attachmentsOpen.value) return
  const root = composerRoot.value
  if (root && !root.contains(e.target as Node)) {
    attachmentsOpen.value = false
  }
}

watch(attachmentsOpen, open => {
  if (open) {
    document.addEventListener('click', onDocClick, true)
  } else {
    document.removeEventListener('click', onDocClick, true)
  }
})
</script>

<template>
  <!-- 全宽渐变遮罩 -->
  <div class="composer-mask" aria-hidden="true"></div>

  <div ref="composerRoot" class="composer-wrap">
    <!-- 附件选项弹窗：位于 composer 上方 -->
    <transition name="attach">
      <div v-if="attachmentsOpen" class="attach-bar" role="menu" aria-label="附件选项">
        <button
          type="button"
          class="attach-item"
          role="menuitem"
          @click="pickFile('image')"
        >
          <span class="attach-icon" data-color="image">
            <UiIcon name="image" :size="18" />
          </span>
          <span class="attach-label">图片</span>
        </button>
        <button
          type="button"
          class="attach-item"
          role="menuitem"
          @click="pickFile('doc')"
        >
          <span class="attach-icon" data-color="doc">
            <UiIcon name="description" :size="18" />
          </span>
          <span class="attach-label">文档</span>
        </button>
      </div>
    </transition>

    <!-- 隐藏的原生文件 input -->
    <input
      ref="imageInput"
      type="file"
      accept="image/*"
      hidden
      @change="onImagePicked"
    />
    <input
      ref="docInput"
      type="file"
      multiple
      accept=".pdf,.doc,.docx,.xls,.xlsx,.ppt,.pptx,.txt,.md,.csv,.html,.json,.log,.py,.js,.ts,.tsx,.java,.c,.cpp,.cxx,.cc,.cs,.go,.css,.php,.yaml,.yml,.ini,.conf"
      hidden
      @change="onDocPicked"
    />

    <!-- 已选附件 chips（位于 composer 之上） -->
    <transition-group v-if="attachments.length || uploading.length" name="chip" tag="div" class="chip-list">
      <div
        v-for="(a, idx) in attachments"
        :key="a.kimi_file_id"
        class="chip"
        :class="{ ready: a.status === 'ready', fail: a.status === 'failed' }"
        :title="`Kimi file_id: ${a.kimi_file_id}`"
      >
        <UiIcon name="description" :size="14" />
        <span class="chip-name">{{ a.filename }}</span>
        <span class="chip-size">{{ formatBytes(a.size) }}</span>
        <span v-if="a.status !== 'ready'" class="chip-status">
          {{ a.status === 'processing' ? '解析中' : '失败' }}
        </span>
        <button
          class="chip-x"
          type="button"
          aria-label="移除附件"
          @click="removeAttachment(idx)"
        >
          <UiIcon name="close" :size="12" />
        </button>
      </div>
      <div
        v-for="u in uploading"
        :key="u.id"
        class="chip uploading"
      >
        <span class="dot-spin"></span>
        <span class="chip-name">{{ u.name }}</span>
        <span class="chip-size">{{ formatBytes(u.size) }}</span>
        <span class="chip-status">上传中</span>
      </div>
    </transition-group>

    <div class="composer" :class="{ focused: text.length > 0 || attachments.length }">
      <textarea
        ref="textarea"
        v-model="text"
        rows="1"
        :placeholder="attachments.length ? '已添加文档，可补充说明后发送' : '输入消息，按 Enter 发送，Shift+Enter 换行...'"
        aria-label="消息输入"
        :disabled="chat.streaming"
        @keydown="handleKeydown"
      ></textarea>

      <button
        class="icon-btn attach-trigger"
        :class="{ active: attachmentsOpen, has: attachments.length > 0 }"
        type="button"
        aria-label="上传文件"
        :aria-expanded="attachmentsOpen"
        :disabled="chat.streaming"
        @click="attachmentsOpen = !attachmentsOpen"
      >
        <UiIcon name="attach_file" :size="20" />
      </button>

      <button
        class="icon-btn mic"
        type="button"
        aria-label="语音输入"
        title="点击进入语音输入"
        @click="goVoiceInput"
      >
        <UiIcon name="mic" :size="20" />
      </button>

      <button
        class="send"
        :class="{ active: canSend, disabled: !canSend }"
        :disabled="!canSend"
        :aria-label="chat.streaming ? '生成中' : '发送'"
        @click="send"
      >
        <UiIcon v-if="!chat.streaming" name="arrow_upward" :size="20" />
        <UiIcon v-else name="stop" :size="18" />
      </button>
    </div>
  </div>
</template>

<style scoped>
/* ===================== 穿模修复：全宽渐变遮罩 ===================== */
.composer-mask {
  position: fixed;
  left: 0;
  right: 0;
  bottom: 0;
  height: 200px;
  background: linear-gradient(
    to bottom,
    transparent 0%,
    rgba(15, 15, 26, 0.85) 50%,
    var(--bg-page) 100%
  );
  z-index: calc(var(--z-sticky) - 1);
  pointer-events: none;
}

/* ===================== 容器 ===================== */
.composer-wrap {
  position: fixed;
  bottom: var(--space-4);
  left: calc(var(--sidebar-width) + var(--space-4));
  right: calc(var(--right-panel-width) + var(--space-4));
  z-index: var(--z-sticky);
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  max-width: 800px;
  margin: 0 auto;
}

/* ===================== 附件弹窗 ===================== */
.attach-bar {
  position: absolute;
  bottom: calc(100% + 8px);
  right: 0;
  display: flex;
  gap: 8px;
  padding: 8px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-dropdown);
  z-index: calc(var(--z-sticky) + 1);
  animation: pop 160ms var(--ease-out);
}

@keyframes pop {
  from { opacity: 0; transform: translateY(6px) scale(0.96); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.attach-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 12px;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: background var(--dur-fast), color var(--dur-fast);
}

.attach-item:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.attach-item:active {
  transform: scale(0.97);
}

.attach-icon {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border-radius: var(--radius-sm);
  background: var(--bg-hover);
  color: var(--brand-primary);
  flex: none;
}

.attach-icon[data-color="doc"] {
  color: var(--color-think);
}

.attach-label {
  font-weight: 500;
  white-space: nowrap;
}

/* ===================== 附件 chips ===================== */
.chip-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  padding: 0 4px;
}

.chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 6px 4px 10px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-full);
  font-size: 12px;
  color: var(--text-primary);
  max-width: 280px;
  min-width: 0;
}

.chip.ready { border-color: var(--brand-primary); background: var(--bg-brand-soft); }
.chip.fail { border-color: var(--text-error); color: var(--text-error); }
.chip.uploading { border-style: dashed; }

.chip-name {
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 160px;
}

.chip-size {
  color: var(--text-disabled);
  font-size: 11px;
}

.chip-status {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: var(--radius-full);
  background: var(--bg-hover);
  color: var(--text-secondary);
}

.chip.ready .chip-status {
  background: var(--brand-primary);
  color: #fff;
}

.chip-x {
  width: 18px;
  height: 18px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: transparent;
  color: var(--text-secondary);
  border: 0;
  cursor: pointer;
}

.chip-x:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.dot-spin {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  border: 1.5px solid var(--brand-primary);
  border-top-color: transparent;
  animation: spin 0.8s linear infinite;
  flex: none;
}

@keyframes spin { to { transform: rotate(360deg); } }

.chip-enter-active, .chip-leave-active {
  transition: opacity var(--dur-fast), transform var(--dur-fast);
}
.chip-enter-from, .chip-leave-to {
  opacity: 0;
  transform: translateY(4px) scale(0.95);
}

/* ===================== 主输入栏 ===================== */
.composer {
  position: relative;
  display: flex;
  align-items: flex-end;
  gap: var(--space-2);
  min-height: var(--composer-min-height);
  max-height: var(--composer-max-height);
  padding: var(--space-3);
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-xl);
  box-shadow: 0 -4px 16px rgba(0, 0, 0, 0.25);
  transition: border-color var(--dur-base), box-shadow var(--dur-base);
}

.composer.focused {
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

textarea {
  flex: 1;
  resize: none;
  min-height: 36px;
  max-height: 168px;
  padding: 8px 4px;
  font-family: var(--font-sans);
  font-size: var(--fs-body);
  line-height: 1.5;
  color: var(--text-primary);
  background: transparent;
  border: 0;
  outline: 0;
}

textarea::placeholder {
  color: var(--text-disabled);
}

textarea:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* ===================== 通用图标按钮 ===================== */
.icon-btn {
  flex: none;
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-full);
  color: var(--text-secondary);
  transition: background var(--dur-fast), color var(--dur-fast), transform var(--dur-fast);
}

.icon-btn:hover:not(:disabled) {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.icon-btn:active:not(:disabled) {
  transform: scale(0.94);
}

.icon-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.attach-trigger.active { background: var(--bg-brand-soft); color: var(--brand-primary); }
.attach-trigger.has { background: var(--bg-brand-soft); color: var(--brand-primary); }

.mic {
  position: relative;
}

.mic:hover {
  color: var(--color-mic);
  background: var(--color-mic-bg);
}

.mic::before {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: var(--radius-full);
  box-shadow: 0 0 0 0 var(--color-mic-border);
  transition: box-shadow var(--dur-base);
  pointer-events: none;
}

.mic:hover::before {
  box-shadow: 0 0 0 4px var(--color-mic-border);
}

/* ===================== 发送按钮 ===================== */
.send {
  flex: none;
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  border-radius: var(--radius-full);
  background: var(--bg-selected);
  color: var(--text-disabled);
  transition: background var(--dur-base), transform var(--dur-fast), box-shadow var(--dur-base);
  border: 0;
  cursor: pointer;
}

.send.active {
  background: var(--brand-gradient);
  color: #FFFFFF;
  box-shadow: 0 2px 6px rgba(99, 102, 241, 0.3);
}

.send.active:hover {
  background: var(--brand-gradient-hover);
  transform: translateY(-1px);
  box-shadow: var(--shadow-brand-soft);
}

.send.active:active {
  transform: scale(0.95);
  background: var(--brand-primary-active);
}

.send.disabled {
  background: var(--bg-hover);
  color: var(--text-disabled);
  cursor: not-allowed;
}

/* ===================== 过渡动画 ===================== */
.attach-enter-active,
.attach-leave-active {
  transition: opacity var(--dur-base) var(--ease-out),
    transform var(--dur-base) var(--ease-out);
}
.attach-enter-from,
.attach-leave-to {
  opacity: 0;
  transform: translateY(6px) scale(0.96);
}

/* ===================== 响应式 ===================== */
@media (max-width: 1100px) {
  .composer-wrap { right: var(--space-4); }
}

@media (max-width: 900px) {
  .composer-wrap {
    left: var(--space-3);
    right: var(--space-3);
    bottom: var(--space-3);
  }
  .composer {
    padding: var(--space-2);
    gap: 4px;
  }
  .icon-btn { width: 32px; height: 32px; }
  .send { width: 36px; height: 36px; }
}
</style>
