import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router'

const request = axios.create({
  baseURL: '/api/v1',
  timeout: 15000,
})

// 是否正在刷新 token
let isRefreshing = false
// 等待 token 刷新期间挂起的请求队列
let pendingRequests = []

// 请求拦截器：自动添加 token
request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器：统一解包和处理错误
request.interceptors.response.use(
  (response) => {
    const res = response.data
    // 后端返回格式：{ code: 200, message: "success", data: {...} }
    if (res.code && res.code >= 300) {
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message))
    }
    // 自动解包，调用方直接拿到 data
    return res.data
  },
  async (error) => {
    const { response, config, message } = error

    // 超时错误
    if (message && message.includes('timeout')) {
      ElMessage.error('请求超时，请稍后重试')
      return Promise.reject(error)
    }

    // 网络错误（无 response）
    if (!response) {
      ElMessage.error('网络连接失败，请检查网络')
      return Promise.reject(error)
    }

    const status = response.status

    // 401 - 未授权，尝试刷新 token
    if (status === 401) {
      // 如果是登录或注册请求，直接显示后端错误信息，不尝试刷新 token
      if (config.url === '/auth/login' || config.url === '/auth/register') {
        const errMsg = response.data?.detail || '手机号或密码错误'
    ElMessage.error(errMsg)
        return Promise.reject(new Error(errMsg))
  }

      // 如果当前已经是刷新 token 的请求出错，直接跳转登录
      if (config.url === '/auth/refresh') {
        clearAuthAndRedirect()
        return Promise.reject(error)
      }

      // 如果正在刷新 token，将请求加入队列等待
      if (isRefreshing) {
        return new Promise((resolve) => {
          pendingRequests.push((newToken) => {
            config.headers.Authorization = `Bearer ${newToken}`
            resolve(request(config))
          })
        })
      }

      isRefreshing = true
      const refreshToken = localStorage.getItem('refresh_token')

      if (!refreshToken) {
        clearAuthAndRedirect()
        return Promise.reject(error)
      }

      try {
        const res = await axios.post('/api/v1/auth/refresh', {}, {
          headers: { Authorization: `Bearer ${refreshToken}` }
        })
        const data = res.data
        if (data.code === 200) {
          const { access_token, refresh_token: newRefreshToken } = data.data
          localStorage.setItem('access_token', access_token)
          localStorage.setItem('refresh_token', newRefreshToken || refreshToken)

          // 重放等待队列中的请求
          pendingRequests.forEach((cb) => cb(access_token))
          pendingRequests = []

          // 重试当前请求
          config.headers.Authorization = `Bearer ${access_token}`
          return request(config)
        } else {
          clearAuthAndRedirect()
          return Promise.reject(error)
        }
      } catch {
        clearAuthAndRedirect()
        return Promise.reject(error)
      } finally {
        isRefreshing = false
      }
    }

    // 403 - 权限不足
    if (status === 403) {
      ElMessage.error('权限不足')
      return Promise.reject(error)
    }

    // 其他错误
    const errMsg = response.data?.message || '请求失败'
    ElMessage.error(errMsg)
    return Promise.reject(error)
  }
)

/**
 * 清除认证信息并跳转到登录页
 */
function clearAuthAndRedirect() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  localStorage.removeItem('user_info')
  router.push('/login')
}

// 封装便捷方法
export function get(url, params = {}) {
  return request.get(url, { params })
}

export function post(url, data = {}) {
  return request.post(url, data)
}

export function put(url, data = {}) {
  return request.put(url, data)
}

export function del(url) {
  return request.delete(url)
}

/**
 * 上传文件（自动设置 Content-Type: multipart/form-data）
 * @param {string} url - 上传地址
 * @param {FormData} formData - 表单数据
 * @param {Function} onProgress - 上传进度回调
 */
export function upload(url, formData, onProgress) {
  return request.post(url, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
    onUploadProgress: onProgress,
  })
}

export default request

