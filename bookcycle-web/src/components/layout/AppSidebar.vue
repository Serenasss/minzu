<template>
  <el-aside class="app-sidebar" width="220px">
    <div class="sidebar-title">
      <el-icon size="20"><Management /></el-icon>
      <span>后台管理</span>
    </div>
    <el-menu
      :default-active="activeMenu"
      router
      class="sidebar-menu"
    >
      <el-menu-item index="/admin/review">
        <el-icon><List /></el-icon>
        <span>审核管理</span>
        <el-badge v-if="appStore.pendingCount > 0" :value="appStore.pendingCount" class="sidebar-badge" />
      </el-menu-item>
      <el-menu-item index="/admin/categories">
        <el-icon><FolderOpened /></el-icon>
        <span>分类管理</span>
      </el-menu-item>
      <el-menu-item index="/admin/tags">
        <el-icon><PriceTag /></el-icon>
        <span>标签管理</span>
      </el-menu-item>
      <el-menu-item index="/">
        <el-icon><HomeFilled /></el-icon>
        <span>返回首页</span>
      </el-menu-item>
    </el-menu>
  </el-aside>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAppStore } from '@/stores/app'

const route = useRoute()
const appStore = useAppStore()

const activeMenu = computed(() => route.path)
</script>

<style lang="scss" scoped>
.app-sidebar {
  position: fixed;
  top: 60px;
  left: 0;
  bottom: 0;
  z-index: 999;
  background: #fff;
  border-right: 1px solid #e4e7ed;
  overflow-y: auto;

  .sidebar-title {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 16px 20px;
    font-size: 16px;
    font-weight: 600;
    color: #303133;
    border-bottom: 1px solid #ebeef5;
  }

  .sidebar-menu {
    border-right: none;

    .el-menu-item {
      height: 48px;
      line-height: 48px;
    }

    .sidebar-badge {
      margin-left: auto;
    }
  }
}
</style>
