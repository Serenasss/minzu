import { post, get } from './request'

/**
 * 用户注册
 * @param {Object} data - { phone, password }
 * @returns {Promise}
 */
export function registerAPI(data) {
  return post('/auth/register', data)
}

/**
 * 用户登录
 * @param {Object} data - { phone, password }
 * @returns {Promise<{ access_token: string, refresh_token: string }>}
 */
export function loginAPI(data) {
  return post('/auth/login', data)
}

/**
 * 刷新 Token
 * @param {Object} data - { refresh_token }
 * @returns {Promise<{ access_token: string, refresh_token: string }>}
 */
export function refreshTokenAPI(data) {
  return post('/auth/refresh', data)
}

/**
 * 获取当前用户信息
 * @returns {Promise<Object>}
 */
export function getMeAPI() {
  return get('/auth/me')
}
