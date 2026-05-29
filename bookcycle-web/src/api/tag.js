import { get, post, del } from './request'

/**
 * 获取所有标签
 * @returns {Promise<Array>}
 */
export function getTagsAPI() {
  return get('/tags')
}

/**
 * 创建标签（管理员）
 * @param {Object} data - { name }
 * @returns {Promise}
 */
export function createTagAPI(data) {
  return post('/tags', data)
}

/**
 * 删除标签（管理员）
 * @param {number} id - 标签ID
 * @returns {Promise}
 */
export function deleteTagAPI(id) {
  return del(`/tags/${id}`)
}
