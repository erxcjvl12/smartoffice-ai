<script setup lang="ts">
import { computed } from 'vue'
import { marked } from 'marked'
import { markedHighlight } from 'marked-highlight'
import hljs from 'highlight.js'

const props = defineProps<{ content: string }>()

marked.use(markedHighlight({
  highlight(code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      return hljs.highlight(code, { language: lang }).value
    }
    return hljs.highlightAuto(code).value
  },
}))

marked.setOptions({ breaks: true, gfm: true })

const rendered = computed(() => {
  if (!props.content) return ''
  try { return marked.parse(props.content) as string } catch { return props.content }
})
</script>

<template>
  <div class="md-content" v-html="rendered" />
</template>

<style>
@import 'highlight.js/styles/github-dark.css';
.md-content { line-height: 1.75; word-break: break-word; }
.md-content h1 { font-size: 1.5rem; font-weight: 700; margin: 1rem 0 0.5rem; }
.md-content h2 { font-size: 1.25rem; font-weight: 700; margin: 0.85rem 0 0.4rem; }
.md-content h3 { font-size: 1.1rem; font-weight: 600; margin: 0.7rem 0 0.35rem; }
.md-content p { margin: 0.4rem 0; }
.md-content ul, .md-content ol { padding-left: 1.5rem; margin: 0.4rem 0; }
.md-content li { margin: 0.15rem 0; }
.md-content blockquote { border-left: 3px solid #64748b; padding-left: 0.8rem; margin: 0.5rem 0; color: #94a3b8; }
.md-content code { background: rgba(100,116,139,0.15); padding: 0.15rem 0.35rem; border-radius: 4px; font-size: 0.9em; }
.md-content pre { position: relative; background: #0d1117; border-radius: 8px; margin: 0.6rem 0; overflow-x: auto; }
.md-content pre code { background: none; padding: 1rem; display: block; font-size: 0.85rem; line-height: 1.6; }
.md-content table { border-collapse: collapse; width: 100%; margin: 0.5rem 0; }
.md-content th, .md-content td { border: 1px solid #30363d; padding: 0.4rem 0.8rem; text-align: left; }
.md-content th { background: rgba(100,116,139,0.12); font-weight: 600; }
.md-content a { color: #58a6ff; text-decoration: none; }
.md-content a:hover { text-decoration: underline; }
.md-content hr { border: none; border-top: 1px solid #30363d; margin: 0.8rem 0; }
.md-content strong { font-weight: 700; }
.md-content em { font-style: italic; }
</style>