import { defineStore } from 'pinia'
import { loginAPI, registerAPI, getMeAPI } from '@/api/auth'
import router from '@/router'

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null,
    token: localStorage.getItem('access_token') || null,
    refreshToken: localStorage.getItem('refresh_token') || null,
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    isAdmin: (state) => state.user?.role === 'admin',
    nickname: (state) => state.user?.nickname || '',
    phone: (state) => state.user?.phone || '',
  },

  actions: {
    /**
     * 用户登录
     */
    async login(phone, password) {
      const data = await loginAPI({ phone, password })
      this.token = data.access_token
      this.refreshToken = data.refresh_token
      localStorage.setItem('access_token', data.access_token)
      localStorage.setItem('refresh_token', data.refresh_token)
      // 获取用户信息
      await this.fetchUser()
    },

    /**
     * 用户注册
     */
    async register(phone, password) {
      await registerAPI({ phone, password })
    },

    /**
     * 获取当前用户信息
     */
    async fetchUser() {
      try {
        const userData = await getMeAPI()
        this.user = userData
        localStorage.setItem('user_info', JSON.stringify(userData))
      } catch (error) {
        console.error('获取用户信息失败:', error)
        // 如果获取用户信息失败（如 token 失效），清除登录状态
        if (error.response?.status === 401) {
          this.logout()
        }
      }
    },

    /**
     * 退出登录
     */
    logout() {
      this.token = null
      this.refreshToken = null
      this.user = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('refresh_token')
      localStorage.removeItem('user_info')
      router.push('/login')
    },

    /**
     * 从 localStorage 恢复会话
     */
    async restoreSession() {
      const token = localStorage.getItem('access_token')
      if (token) {
        this.token = token
        this.refreshToken = localStorage.getItem('refresh_token')
        // 尝试从缓存恢复用户信息
        const cachedUser = localStorage.getItem('user_info')
        if (cachedUser) {
          try {
            this.user = JSON.parse(cachedUser)
          } catch {
            this.user = null
          }
        }
        // 刷新用户信息
        await this.fetchUser()
      }
    },
  },
})
