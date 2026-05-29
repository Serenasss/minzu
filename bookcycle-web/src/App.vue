<template>
  <div id="app-wrapper">
    <AppHeader />
    <div class="app-main" :class="{ 'has-sidebar': authStore.isAdmin && showSidebar }">
      <AppSidebar v-if="authStore.isAdmin && showSidebar" />
      <main class="app-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppSidebar from '@/components/layout/AppSidebar.vue'

const authStore = useAuthStore()
const route = useRoute()

// 是否显示侧边栏：管理员且在后台管理页面
const showSidebar = computed(() => {
  return route.path.startsWith('/admin')
})
</script>

<style lang="scss">
#app-wrapper {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.app-main {
  display: flex;
  flex: 1;
  padding-top: 60px;

  &.has-sidebar {
    .app-content {
      margin-left: 220px;
      width: calc(100% - 220px);
    }
  }
}

.app-content {
  flex: 1;
  width: 100%;
  padding: 20px;
  background-color: #f5f7fa;
  min-height: calc(100vh - 60px);

  @media (max-width: 768px) {
    padding: 12px;
  }
}
</style>
