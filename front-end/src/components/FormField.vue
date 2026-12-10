<script setup lang="ts">
import { ref, computed, useId } from 'vue'

const props = withDefaults(defineProps<{
  label?: string
  modelValue: string
  type?: string
  placeholder?: string
  required?: boolean
  error?: string
  hint?: string
  /** hint 的语义状态：'neutral' | 'success' | 'warning' | 'error' */
  hintState?: 'neutral' | 'success' | 'warning' | 'error'
  icon?: string
  /** 是否将图标渲染在输入框内左侧（而非 label 内） */
  leadingIcon?: boolean
  disabled?: boolean
}>(), {
  type: 'text',
  leadingIcon: false,
  hintState: 'neutral',
})

const emit = defineEmits<{
  'update:modelValue': [v: string]
}>()

const id = useId()
const focused = ref(false)
const visible = ref(false)
const inputType = computed(() => {
  if (props.type !== 'password') return props.type
  return visible.value ? 'text' : 'password'
})

function onInput(e: Event): void {
  emit('update:modelValue', (e.target as HTMLInputElement).value)
}
</script>

<template>
  <div
    class="field"
    :class="{
      focused,
      error: !!error,
      disabled,
      'has-leading': leadingIcon && icon,
    }"
  >
    <label v-if="label" :for="id" class="label">
      <span v-if="icon && !leadingIcon" class="material-symbols-outlined">{{ icon }}</span>
      <span>{{ label }}</span>
      <span v-if="optional" class="opt">选填</span>
    </label>
    <div class="input-wrap">
      <!-- 输入框内左图标 -->
      <span
        v-if="icon && leadingIcon"
        class="leading material-symbols-outlined"
        aria-hidden="true"
      >{{ icon }}</span>
      <input
        :id="id"
        :type="inputType"
        :value="modelValue"
        :placeholder="placeholder"
        :required="required"
        :disabled="disabled"
        :autocomplete="autocomplete"
        :class="{ 'with-leading': leadingIcon && icon }"
        @input="onInput"
        @focus="focused = true"
        @blur="focused = false"
      />
      <button
        v-if="showPasswordToggle && type === 'password'"
        type="button"
        class="suffix"
        aria-label="切换密码可见性"
        @click="visible = !visible"
      >
        <span class="material-symbols-outlined">{{ visible ? 'visibility_off' : 'visibility' }}</span>
      </button>
    </div>
    <div v-if="error" class="msg error">{{ error }}</div>
    <div v-else-if="hint" class="msg" :class="`hint-${hintState}`">
      <span v-if="hintState === 'success'" class="material-symbols-outlined hint-icon">check_circle</span>
      {{ hint }}
    </div>
  </div>
</template>

<style scoped>
.field {
  display: flex;
  flex-direction: column;
  gap: 6px;
  width: 100%;
}

.label {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  font-size: var(--fs-body-sm);
  font-weight: 500;
  color: var(--text-secondary);
}

.label :deep(.material-symbols-outlined) {
  font-size: 16px;
}

.opt {
  font-size: 10px;
  color: var(--text-disabled);
  background: var(--bg-hover);
  padding: 2px 6px;
  border-radius: var(--radius-sm);
}

.input-wrap {
  position: relative;
  display: flex;
  align-items: center;
  background: var(--bg-hover);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  transition: border-color var(--dur-base), box-shadow var(--dur-base);
  height: 48px;
}

.field.focused .input-wrap {
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.field.error .input-wrap {
  border-color: var(--text-error);
}

/* ============ 输入框内左图标 ============ */
.leading {
  position: absolute;
  left: 14px;
  top: 50%;
  transform: translateY(-50%);
  color: var(--text-secondary);
  font-size: 20px;
  line-height: 1;
  pointer-events: none;
  transition: color var(--dur-fast);
}

.field.focused .leading {
  color: var(--brand-primary);
}

input {
  flex: 1;
  width: 100%;
  height: 100%;
  padding: 0 var(--space-4);
  background: transparent;
  border: 0;
  outline: 0;
  font-size: var(--fs-body);
  color: var(--text-primary);
}

/* 当存在左图标时，给输入框让出空间 */
input.with-leading {
  padding-left: 42px;
}

input::placeholder {
  color: var(--text-disabled);
}

input:disabled {
  color: var(--text-secondary);
  cursor: not-allowed;
}

.suffix {
  width: 36px;
  height: 36px;
  display: grid;
  place-items: center;
  color: var(--text-secondary);
  border-radius: var(--radius-sm);
  margin-right: 6px;
  transition: color var(--dur-fast);
  flex: none;
}

.suffix:hover {
  color: var(--text-primary);
}

.suffix :deep(.material-symbols-outlined) {
  font-size: 18px;
}

.msg {
  font-size: var(--fs-body-sm);
  padding: 0 var(--space-1);
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.msg.error {
  color: var(--text-error);
}

.msg.hint-neutral {
  color: var(--text-disabled);
}

.msg.hint-success {
  color: #22c55e;
}

.msg.hint-warning {
  color: #f59e0b;
}

.msg.hint-error {
  color: var(--text-error);
}

.hint-icon {
  font-size: 14px;
}
</style>
