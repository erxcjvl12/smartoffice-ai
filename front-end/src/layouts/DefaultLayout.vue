<script setup lang="ts">
import { onMounted } from 'vue'
import AppHeader from '../components/AppHeader.vue'
import AppSidebar from '../components/AppSidebar.vue'
import RightPanel from '../components/RightPanel.vue'
import { useUserStore } from '../stores/user'
import { useUiStore } from '../stores/ui'

const user = useUserStore()
const ui = useUiStore()

onMounted(() => {
  user.restoreSession()
})
</script>

<template>
  <div class="default-layout" :class="{ 'panel-open': ui.rightPanelOpen }">
    <AppSidebar />
    <div class="main">
      <AppHeader />
      <main class="content">
        <router-view />
      </main>
    </div>
    <RightPanel />
  </div>
</template>

<style scoped>
.default-layout {
  min-height: 100vh;
  background: var(--bg-page);
}

.main {
  margin-left: var(--sidebar-width);
  min-height: 100vh;
  transition: margin-right var(--dur-mid) var(--ease-in-out);
  margin-right: 0;
}

.default-layout.panel-open .main {
  margin-right: var(--right-panel-width);
}

.content {
  padding-top: var(--header-height);
  min-height: 100vh;
}

@media (max-width: 900px) {
  .main {
    margin-left: 0;
  }
  .default-layout.panel-open .main {
    margin-right: 0;
  }
}
</style>
