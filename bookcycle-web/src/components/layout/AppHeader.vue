<template>
  <el-header class="app-header">
    <div class="header-inner">
      <!-- 左侧：Logo + 平台名称 -->
      <div class="header-left">
        <router-link to="/" class="logo">
          <el-icon :size="28" color="#409eff"><Reading /></el-icon>
          <span class="logo-text">BookCycle</span>
        </router-link>
      </div>

      <!-- 中间：导航菜单 -->
      <div class="header-center">
        <el-menu
          :default-active="activeMenu"
          mode="horizontal"
          router
          :ellipsis="false"
          class="header-menu desktop-menu"
        >
          <el-menu-item index="/">
            <el-icon><HomeFilled /></el-icon>
            <span>书库</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isLoggedIn" index="/publish">
            <el-icon><Plus /></el-icon>
            <span>发布书籍</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isLoggedIn" index="/my-books">
            <el-icon><Collection /></el-icon>
            <span>我的书籍</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isAdmin" index="/admin/review">
            <el-icon><Management /></el-icon>
            <span>审核管理</span>
            <el-badge v-if="appStore.pendingCount > 0" :value="appStore.pendingCount" class="pending-badge" />
          </el-menu-item>
          <el-menu-item v-if="authStore.isAdmin" index="/admin/categories">
            <el-icon><FolderOpened /></el-icon>
            <span>分类管理</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isAdmin" index="/admin/tags">
            <el-icon><PriceTag /></el-icon>
            <span>标签管理</span>
          </el-menu-item>
        </el-menu>
      </div>

      <!-- 右侧：动态按钮/用户下拉 -->
      <div class="header-right">
        <template v-if="authStore.isLoggedIn">
          <el-dropdown trigger="click" @command="handleCommand">
            <span class="user-info">
              <el-avatar :size="32" icon="UserFilled" />
              <span class="username">{{ authStore.nickname || authStore.phone }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>个人中心
                </el-dropdown-item>
                <el-dropdown-item v-if="authStore.isAdmin" command="admin-review">
                  <el-icon><Management /></el-icon>审核管理
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </template>
        <template v-else>
          <el-button type="primary" plain @click="router.push('/login')">登录</el-button>
          <el-button type="primary" @click="router.push('/register')" class="register-btn">注册</el-button>
        </template>

        <!-- 移动端：汉堡菜单按钮 -->
        <el-button
          class="hamburger-btn"
          text
          @click="toggleMobileMenu"
        >
          <el-icon :size="24">
            <component :is="isMobileMenuOpen ? 'Fold' : 'Expand'" />
          </el-icon>
        </el-button>
      </div>
    </div>

    <!-- 移动端：下拉菜单 -->
    <transition name="slide-down">
      <div v-if="isMobileMenuOpen" class="mobile-menu">
        <el-menu
          :default-active="activeMenu"
          router
          @select="isMobileMenuOpen = false"
        >
          <el-menu-item index="/">
            <el-icon><HomeFilled /></el-icon>
            <span>书库</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isLoggedIn" index="/publish">
            <el-icon><Plus /></el-icon>
            <span>发布书籍</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isLoggedIn" index="/my-books">
            <el-icon><Collection /></el-icon>
            <span>我的书籍</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isAdmin" index="/admin/review">
            <el-icon><Management /></el-icon>
            <span>审核管理</span>
            <el-badge v-if="appStore.pendingCount > 0" :value="appStore.pendingCount" class="pending-badge" />
          </el-menu-item>
          <el-menu-item v-if="authStore.isAdmin" index="/admin/categories">
            <el-icon><FolderOpened /></el-icon>
            <span>分类管理</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isAdmin" index="/admin/tags">
            <el-icon><PriceTag /></el-icon>
            <span>标签管理</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isLoggedIn" index="/profile">
            <el-icon><User /></el-icon>
            <span>个人中心</span>
          </el-menu-item>
          <el-menu-item v-if="authStore.isLoggedIn" @click="handleLogout">
            <el-icon><SwitchButton /></el-icon>
            <span>退出登录</span>
          </el-menu-item>
          <template v-if="!authStore.isLoggedIn">
            <el-menu-item index="/login">
              <el-icon><UserFilled /></el-icon>
              <span>登录</span>
            </el-menu-item>
            <el-menu-item index="/register">
              <el-icon><EditPen /></el-icon>
              <span>注册</span>
            </el-menu-item>
          </template>
        </el-menu>
      </div>
    </transition>
  </el-header>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useAppStore } from '@/stores/app'
const route = useRoute()
const router = useRouter()
const authStore = useAuthStore()
const appStore = useAppStore()

const isMobileMenuOpen = ref(false)

const activeMenu = computed(() => {
  const path = route.path
  if (path.startsWith('/admin/review')) return '/admin/review'
  if (path.startsWith('/admin/categories')) return '/admin/categories'
  if (path.startsWith('/admin/tags')) return '/admin/tags'
  if (path.startsWith('/my-books')) return '/my-books'
  if (path.startsWith('/publish') || path.includes('/edit')) return '/publish'
  return '/'
})

function toggleMobileMenu() {
  isMobileMenuOpen.value = !isMobileMenuOpen.value
}

function handleCommand(command) {
  if (command === 'logout') {
    handleLogout()
  } else if (command === 'admin-review') {
    router.push('/admin/review')
  } else {
    router.push(`/${command}`)
  }
}

function handleLogout() {
  authStore.logout()
  isMobileMenuOpen.value = false
}

function handleResize() {
  if (window.innerWidth > 768) {
    isMobileMenuOpen.value = false
  }
}

onMounted(() => {
  if (authStore.isAdmin) {
    appStore.fetchPendingCount()
  }
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
.app-header {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 1000;
  height: 60px !important;
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  padding: 0 !important;

  .header-inner {
    display: flex;
    align-items: center;
    height: 100%;
    max-width: 1400px;
    margin: 0 auto;
    padding: 0 20px;
  }

  .header-left {
    flex-shrink: 0;

    .logo {
      display: flex;
      align-items: center;
      text-decoration: none;
      gap: 6px;

      .logo-text {
        font-size: 20px;
        font-weight: 700;
        color: #409eff;
        letter-spacing: 1px;
      }
    }
  }

  .header-center {
    flex: 1;
    display: flex;
    justify-content: center;
    overflow: hidden;
    padding: 0 24px;

    .header-menu {
      border-bottom: none !important;

      .el-menu-item {
        height: 60px;
        line-height: 60px;
      }
    }

    .pending-badge {
      margin-left: 4px;
    }
  }

  .header-right {
    flex-shrink: 0;
    display: flex;
    align-items: center;
    gap: 8px;

    .register-btn {
      margin-left: 4px;
    }

    .user-info {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      padding: 4px 8px;
      border-radius: 4px;
      transition: background-color 0.2s;

      &:hover {
        background-color: #f5f7fa;
      }

      .username {
        font-size: 14px;
        color: #303133;
        max-width: 100px;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    }

    .hamburger-btn {
      display: none;
    }
  }

  // 移动端下拉菜单
  .mobile-menu {
    position: fixed;
    top: 60px;
    left: 0;
    right: 0;
    bottom: 0;
    background: #fff;
    overflow-y: auto;
    z-index: 999;
    padding: 8px 0;

    .el-menu {
      border-right: none;

      .el-menu-item {
        height: 48px;
        line-height: 48px;
      }

      .pending-badge {
        margin-left: auto;
      }
    }
  }

  // 移动端过渡动画
  .slide-down-enter-active,
  .slide-down-leave-active {
    transition: all 0.3s ease;
  }

  .slide-down-enter-from,
  .slide-down-leave-to {
    opacity: 0;
    transform: translateY(-10px);
  }
}

// 响应式：移动端
@media (max-width: 768px) {
  .app-header {
    .header-inner {
      padding: 0 12px;
    }

    .header-center {
      padding: 0;

      .desktop-menu {
        display: none;
      }
    }

    .header-right {
      margin-left: auto;

      .username {
        display: none;
      }

      .register-btn {
        display: none;
      }

      .hamburger-btn {
        display: inline-flex;
      }
    }
  }
}
</style>
