<script setup lang="ts">
import { ref, computed } from 'vue'
import { useUiStore } from '../../stores/ui'
import Lightbox from '../../components/Lightbox.vue'
import UiIcon from '../../components/UiIcon.vue'

const ui = useUiStore()

const search = ref('')
const activeType = ref('全部')
const sort = ref<'newest' | 'hot'>('newest')
const lightboxOpen = ref(false)
const lightboxIndex = ref(0)

const types = ['全部', '写实', '动漫', '油画', '水彩', '素描', '赛博朋克']

const images = ref(Array.from({ length: 12 }, (_, i) => ({
  id: 'img-' + i,
  url: `https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=sample%20art%20${i}&image_size=square`,
  type: types[Math.floor(Math.random() * (types.length - 1)) + 1],
  title: `创作 ${i + 1}`,
  createdAt: new Date(Date.now() - i * 1000 * 60 * 60).toISOString(),
  hot: 100 - i * 7,
})))

const filtered = computed(() => {
  let list = images.value
  if (activeType.value !== '全部') list = list.filter(i => i.type === activeType.value)
  if (search.value) list = list.filter(i => i.title.toLowerCase().includes(search.value.toLowerCase()))
  list = [...list].sort((a, b) => {
    if (sort.value === 'newest') return new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
    return b.hot - a.hot
  })
  return list
})

function open(i: number): void {
  lightboxIndex.value = i
  lightboxOpen.value = true
}

function remove(id: string, e: Event): void {
  e.stopPropagation()
  if (confirm('确定删除此图片？')) {
    images.value = images.value.filter(i => i.id !== id)
    ui.pushToast('已删除', 'success')
  }
}

function download(e: Event, url: string): void {
  e.stopPropagation()
  ui.pushToast('下载已开始…', 'success')
  // 真实实现需后端签名 URL
  void url
}
</script>

<template>
  <div class="gallery">
    <header class="head">
      <div>
        <h1>图片画廊</h1>
        <p>管理你生成的所有图片</p>
      </div>
      <div class="head-right">
        <div class="search-box">
          <UiIcon name="search" :size="16" className="search-icon" />
          <input v-model="search" type="text" placeholder="搜索图片..." />
        </div>
        <select v-model="sort" class="select">
          <option value="newest">最新</option>
          <option value="hot">最热</option>
        </select>
      </div>
    </header>

    <div class="filters">
      <button
        v-for="t in types"
        :key="t"
        class="chip"
        :class="{ active: activeType === t }"
        @click="activeType = t"
      >{{ t }}</button>
    </div>

    <div class="grid">
      <div
        v-for="(img, i) in filtered"
        :key="img.id"
        class="card"
        @click="open(i)"
      >
        <img :src="img.url" :alt="img.title" loading="lazy" />
        <div class="hover">
          <span class="title">{{ img.title }}</span>
          <span class="type">{{ img.type }}</span>
        </div>
        <div class="actions">
          <button class="action" :aria-label="`放大 ${img.title}`" @click.stop="open(i)">
            <UiIcon name="zoom_in" :size="16" />
          </button>
          <button class="action" :aria-label="`下载 ${img.title}`" @click.stop="download($event, img.url)">
            <UiIcon name="download" :size="16" />
          </button>
          <button class="action danger" :aria-label="`删除 ${img.title}`" @click.stop="remove(img.id, $event)">
            <UiIcon name="delete" :size="16" />
          </button>
        </div>
      </div>
    </div>

    <div v-if="filtered.length === 0" class="empty">
      <UiIcon name="image" :size="48" />
      <h3>暂无图片</h3>
      <p>尝试调整筛选条件或去绘画页生成新作品</p>
    </div>

    <Lightbox
      v-if="lightboxOpen"
      :images="filtered.map(i => i.url)"
      :start-index="lightboxIndex"
      @close="lightboxOpen = false"
    />
  </div>
</template>

<style scoped>
.gallery {
  padding: 24px 32px;
  min-height: 100%;
}

.head {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  margin-bottom: 20px;
  gap: 16px;
  flex-wrap: wrap;
}

.head h1 {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.head p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
}

.head-right {
  display: flex;
  gap: 12px;
  align-items: center;
}

.search-box {
  position: relative;
  width: 240px;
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
  padding: 0 12px 0 36px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  font-size: 14px;
  color: var(--text-primary);
}

.search-box input::placeholder {
  color: var(--text-disabled);
}

.search-box input:focus {
  outline: none;
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-focus);
}

.select {
  height: 36px;
  padding: 0 12px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  color: var(--text-primary);
  font-size: 14px;
  cursor: pointer;
}

.filters {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.chip {
  padding: 6px 14px;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-full);
  font-size: 13px;
  color: var(--text-secondary);
  transition: all 200ms;
}

.chip:hover {
  background: var(--bg-hover);
  color: var(--text-primary);
}

.chip.active {
  background: var(--bg-brand-soft);
  border-color: var(--brand-primary);
  color: var(--brand-primary);
}

.grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 16px;
}

.card {
  position: relative;
  aspect-ratio: 1;
  background: var(--bg-card);
  border: 1px solid var(--border-base);
  border-radius: var(--radius-lg);
  overflow: hidden;
  cursor: pointer;
  transition: transform 200ms, border-color 200ms, box-shadow 200ms;
}

.card img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 300ms;
}

.card:hover {
  transform: translateY(-4px);
  border-color: var(--brand-primary);
  box-shadow: var(--shadow-hover);
}

.card:hover img {
  transform: scale(1.05);
}

.hover {
  position: absolute;
  inset: auto 0 0 0;
  padding: 16px 12px 12px;
  background: linear-gradient(180deg, transparent 0%, rgba(15, 15, 26, 0.85) 100%);
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  opacity: 0;
  transition: opacity 200ms;
  color: #FFFFFF;
}

.card:hover .hover { opacity: 1; }

.title {
  font-size: 13px;
  font-weight: 500;
}

.type {
  font-size: 11px;
  padding: 2px 8px;
  background: rgba(99, 102, 241, 0.3);
  border-radius: var(--radius-full);
}

.actions {
  position: absolute;
  top: 8px;
  right: 8px;
  display: flex;
  gap: 4px;
  opacity: 0;
  transition: opacity 200ms;
}

.card:hover .actions { opacity: 1; }

.action {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  background: rgba(26, 26, 46, 0.85);
  border-radius: var(--radius-sm);
  color: #FFFFFF;
  backdrop-filter: blur(8px);
  transition: background 200ms, color 200ms;
}

.action:hover {
  background: rgba(99, 102, 241, 0.9);
}

.action.danger:hover {
  background: rgba(239, 68, 68, 0.9);
}

.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 0;
  color: var(--text-disabled);
}

.empty :deep(.material-symbols-outlined) {
  margin-bottom: 16px;
}

.empty h3 {
  font-size: 16px;
  font-weight: 500;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.empty p {
  font-size: 13px;
  margin: 0;
}
</style>
