<script setup lang="ts">
/**
 * FloatModal - 鎮诞寮圭獥缁勪欢
 *
 * 銆愯В鍐冲唴瀹圭┛閫忥紙绌挎ā锛夐棶棰樼殑鍏抽敭璁捐銆?
 *  1. <Teleport to="body"> 鎶婂脊绐楃洿鎺ユ覆鏌撳埌 <body> 鏍硅妭鐐?
 *     鈫?閬垮紑鐖剁骇 transform / filter / will-change / perspective
 *       绛夊睘鎬у垱寤虹殑灞€閮ㄥ爢鍙犱笂涓嬫枃锛岀‘淇?position: fixed 鐢熸晥
 *  2. 閬僵灞備笌鍐呭灞傚潎涓?fixed + inset-0 + z-[9999]
 *     鈫?濮嬬粓瑕嗙洊鏁翠釜瑙嗗彛锛岀墿鐞嗛殧缁濆簳灞傚唴瀹?
 *  3. 浣跨敤 "position: fixed" 婊氬姩閿佸畾鎶€宸?
 *     鈫?鍏煎 iOS Safari 鐨勫脊鎬ф粴鍔紝璁板綍骞惰繕鍘熸粴鍔ㄤ綅缃?
 *  4. 鍏抽棴鏃惰嚜鍔ㄨ繕鍘?body 鍘熸牱寮忎笌婊氬姩浣嶇疆
 *
 * 銆愪緷璧栬鏄庛€?
 *  鏈粍浠朵娇鐢?Tailwind CSS 宸ュ叿绫伙紙fixed / inset-0 / z-[9999] / 绛夛級銆?
 *  鑻ラ」鐩湭闆嗘垚 Tailwind锛岃鎵ц锛?
 *     npm i -D tailwindcss postcss autoprefixer
 *     npx tailwindcss init -p
 *  骞跺湪 tailwind.config.js 鐨?content 涓姞鍏?src 下所有 Vue 和 TypeScript 文件
 */

import { watch, onBeforeUnmount, computed } from 'vue'

/** 缁勪欢 Props */
interface Props {
  /** 鏄惁鎵撳紑寮圭獥锛坴-model:open锛?*/
  open: boolean
  /** 鏍囬锛涘悓鏃朵篃鍙€氳繃 #header 鎻掓Ы鑷畾涔?*/
  title?: string
  /** 棰勮灏哄锛屽皢涓?width 鍚屾椂浣跨敤鏃朵互 width 浼樺厛 */
  size?: 'sm' | 'md' | 'lg' | 'xl' | '2xl' | 'full'
  /** 鑷畾涔夋渶澶у搴︼紙濡?'480px'銆?60vw'锛夛紝浼犲叆鏃惰鐩?size */
  width?: string
  /** 鐐瑰嚮閬僵鏄惁鍏抽棴锛岄粯璁?true */
  closeOnBackdrop?: boolean
  /** 鎸?Esc 鏄惁鍏抽棴锛岄粯璁?true */
  closeOnEsc?: boolean
  /** 鏄惁鏄剧ず鍙充笂瑙掑叧闂寜閽紝榛樿 true */
  showClose?: boolean
  /** 鍐呭鍖烘槸鍚﹀厑璁告粴鍔紙榛樿 true锛岃秴鍑?max-h 鍗虫粴鍔級 */
  scrollable?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  size: 'md',
  closeOnBackdrop: true,
  closeOnEsc: true,
  showClose: true,
  scrollable: true,
})

/** 缁勪欢浜嬩欢 */
const emit = defineEmits<{
  /** 鍏抽棴鏃惰Е鍙?*/
  close: []
  /** v-model 鍙屽悜缁戝畾 */
  'update:open': [value: boolean]
}>()

/* ===================== 婊氬姩閿佸畾锛堣В鍐冲簳灞傚唴瀹归€忓嚭锛?===================== */

// 璁板綍鍘?body 鏍峰紡锛屽叧闂椂杩樺師
let savedBodyStyles: {
  overflow: string
  paddingRight: string
  position: string
  top: string
  width: string
} = {
  overflow: '',
  paddingRight: '',
  position: '',
  top: '',
  width: '',
}
// 璁板綍鎵撳紑寮圭獥鏃剁殑婊氬姩浣嶇疆
let savedScrollY = 0

/** 閿佸畾 body 婊氬姩 */
function lockBodyScroll(): void {
  if (typeof window === 'undefined') return
  // 宸查攣瀹氬垯璺宠繃
  if (document.body.style.position === 'fixed') return

  // 1) 璁板綍褰撳墠婊氬姩浣嶇疆
  savedScrollY = window.scrollY || window.pageYOffset || 0

  // 2) 璁＄畻婊氬姩鏉″搴︼紝閬垮厤鍐呭璺冲姩
  const scrollbarWidth = window.innerWidth - document.documentElement.clientWidth

  // 3) 淇濆瓨鍘熸牱寮?
  savedBodyStyles = {
    overflow: document.body.style.overflow,
    paddingRight: document.body.style.paddingRight,
    position: document.body.style.position,
    top: document.body.style.top,
    width: document.body.style.width,
  }

  // 4) 搴旂敤閿佸畾鏍峰紡
  //    position: fixed + top: -scrollY 鏄叧閿細
  //    - 瑙嗚涓婁繚鎸佸綋鍓嶆粴鍔ㄤ綅缃紙閬垮厤椤甸潰璺冲埌椤堕儴锛?
  //    - 鐗╃悊涓婄姝㈡粴鍔紙iOS Safari 涔熻兘褰诲簳绂佹寮规€ф粴鍔級
  document.body.style.overflow = 'hidden'
  document.body.style.paddingRight = `${scrollbarWidth}px`
  document.body.style.position = 'fixed'
  document.body.style.top = `-${savedScrollY}px`
  document.body.style.left = '0'
  document.body.style.right = '0'
  document.body.style.width = '100%'
}

/** 杩樺師 body 婊氬姩 */
function unlockBodyScroll(): void {
  if (typeof window === 'undefined') return
  if (document.body.style.position !== 'fixed') return

  // 1) 杩樺師 body 鏍峰紡
  document.body.style.overflow = savedBodyStyles.overflow
  document.body.style.paddingRight = savedBodyStyles.paddingRight
  document.body.style.position = savedBodyStyles.position
  document.body.style.top = savedBodyStyles.top
  document.body.style.left = ''
  document.body.style.right = ''
  document.body.style.width = savedBodyStyles.width

  // 2) 杩樺師婊氬姩浣嶇疆锛堝洜涓轰箣鍓嶆槸 fixed 娓叉煋锛岄渶瑕佷富鍔?scrollTo锛?
  window.scrollTo(0, savedScrollY)
}

/* ===================== 浜嬩欢澶勭悊 ===================== */

function handleClose(): void {
  emit('close')
  emit('update:open', false)
}

function onBackdropClick(): void {
  if (props.closeOnBackdrop) handleClose()
}

function onKeydown(e: KeyboardEvent): void {
  if (!props.open) return
  if (props.closeOnEsc && e.key === 'Escape') {
    e.stopPropagation()
    handleClose()
  }
}

/* ===================== 鐢熷懡鍛ㄦ湡涓?watch ===================== */

watch(
  () => props.open,
  isOpen => {
    if (isOpen) {
      lockBodyScroll()
      document.addEventListener('keydown', onKeydown)
    } else {
      unlockBodyScroll()
      document.removeEventListener('keydown', onKeydown)
    }
  },
  { immediate: true }
)

// 缁勪欢鍗歌浇鏃剁‘淇濇竻鐞嗭紙闃叉寮圭獥鎵撳紑涓矾鐢卞垏鎹㈠鑷撮攣姝伙級
onBeforeUnmount(() => {
  unlockBodyScroll()
  document.removeEventListener('keydown', onKeydown)
})

/* ===================== 鏍峰紡璁＄畻 ===================== */

const sizeClassMap: Record<NonNullable<Props['size']>, string> = {
  sm: 'sm:max-w-sm',
  md: 'sm:max-w-md',
  lg: 'sm:max-w-lg',
  xl: 'sm:max-w-xl',
  '2xl': 'sm:max-w-2xl',
  full: 'sm:max-w-4xl',
}

const sizeClass = computed(() => sizeClassMap[props.size])
</script>

<template>
  <!--
    Teleport to="body" 鏄В鍐?鍐呭绌块€?鐨勬牳蹇冿細
    寮圭獥浼氳劚绂诲綋鍓嶇粍浠舵爲锛岃鎻掑叆鍒?<body> 鏈熬锛?
    浠讳綍鐖剁骇鐨?transform / filter / will-change / perspective
    閮戒笉鍐嶅奖鍝嶆湰寮圭獥鐨?fixed 瀹氫綅涓?z-index銆?
  -->
  <Teleport to="body">
    <Transition
      enter-active-class="transition-opacity duration-200 ease-out"
      enter-from-class="opacity-0"
      enter-to-class="opacity-100"
      leave-active-class="transition-opacity duration-200 ease-in"
      leave-from-class="opacity-100"
      leave-to-class="opacity-0"
    >
      <div
        v-if="open"
        class="fixed inset-0 z-[9999] flex items-center justify-center p-4 sm:p-6"
        role="dialog"
        aria-modal="true"
        :aria-labelledby="title || $slots.header ? 'float-modal-title' : undefined"
      >
        <!--
          閬僵灞傦細fixed + inset-0 瑕嗙洊鏁翠釜瑙嗗彛
          - 鍗婇€忔槑榛戣壊锛坆g-black/70锛?
          - 杞绘ā绯婏紙backdrop-blur-sm锛夋彁鍗囪瑙夊眰娆?
          - 闃绘柇 pointer-events 璁╃敤鎴锋棤娉曚笌搴曞眰鍐呭浜や簰
          - 鐐瑰嚮瑙﹀彂鍏抽棴
        -->
        <div
          class="absolute inset-0 bg-black/70 backdrop-blur-sm"
          aria-hidden="true"
          @click="onBackdropClick"
        ></div>

        <!--
          寮圭獥涓讳綋锛氱浉瀵瑰畾浣嶆诞浜庨伄缃╀箣涓?
          - max-h-[90vh] 闃叉瓒呴暱鍐呭婧㈠嚭瑙嗗彛
          - 鐙珛 Transition 瀹炵幇 "缂╂斁 + 杞诲井涓婄Щ" 鍏ュ満鍔ㄧ敾
        -->
        <Transition
          enter-active-class="transition-all duration-300 ease-out"
          enter-from-class="opacity-0 scale-95 translate-y-2"
          enter-to-class="opacity-100 scale-100 translate-y-0"
          leave-active-class="transition-all duration-200 ease-in"
          leave-from-class="opacity-100 scale-100 translate-y-0"
          leave-to-class="opacity-0 scale-95 translate-y-2"
        >
          <div
            v-if="open"
            class="relative flex w-full flex-col overflow-hidden rounded-2xl border border-slate-700 bg-slate-900 text-slate-100 shadow-2xl ring-1 ring-white/5 max-h-[90vh]"
            :class="[sizeClass]"
            :style="width ? { maxWidth: width } : undefined"
            role="document"
            @click.stop
          >
            <!-- 澶撮儴锛氭爣棰?+ 鍏抽棴鎸夐挳 -->
            <header
              v-if="title || $slots.header || showClose"
              class="flex flex-none items-center justify-between gap-4 border-b border-slate-700 px-6 py-4"
            >
              <slot name="header">
                <h3
                  v-if="title"
                  id="float-modal-title"
                  class="m-0 text-lg font-semibold text-slate-100"
                >
                  {{ title }}
                </h3>
              </slot>
              <button
                v-if="showClose"
                type="button"
                class="ml-auto inline-flex h-8 w-8 flex-none items-center justify-center rounded-md text-slate-400 transition-colors hover:bg-slate-800 hover:text-rose-400 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500"
                aria-label="鍏抽棴寮圭獥"
                @click="handleClose"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  class="h-5 w-5"
                  viewBox="0 0 20 20"
                  fill="currentColor"
                  aria-hidden="true"
                >
                  <path
                    fill-rule="evenodd"
                    d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z"
                    clip-rule="evenodd"
                  />
                </svg>
              </button>
            </header>

            <!-- 鍐呭鍖猴細鍙粴鍔紱max-h 鐢辩埗瀹瑰櫒鎺у埗 -->
            <div
              class="flex-1 overflow-y-auto px-6 py-5 leading-relaxed text-slate-200"
              :class="{ 'overflow-visible': !scrollable }"
            >
              <slot />
            </div>

            <!-- 搴曢儴鎿嶄綔鍖?-->
            <footer
              v-if="$slots.footer"
              class="flex flex-none justify-end gap-3 border-t border-slate-700 px-6 py-4"
            >
              <slot name="footer" />
            </footer>
          </div>
        </Transition>
      </div>
    </Transition>
  </Teleport>
</template>
