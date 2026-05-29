import { get, post, put, del } from './request'

/**
 * 获取分类树
 * @returns {Promise<Array>}
 */
export function getCategoriesAPI() {
  return get('/categories')
}

/**
 * 获取扁平分类列表
 * @returns {Promise<Array>}
 */
export function getFlatCategoriesAPI() {
  return get('/categories/flat')
}

/**
 * 创建分类（管理员）
 * @param {Object} data - { name, parent_id, sort_order }
 * @returns {Promise}
 */
export function createCategoryAPI(data) {
  return post('/categories', data)
}

/**
 * 更新分类（管理员）
 * @param {number} id - 分类ID
 * @param {Object} data - { name, parent_id, sort_order }
 * @returns {Promise}
 */
export function updateCategoryAPI(id, data) {
  return put(`/categories/${id}`, data)
}

/**
 * 删除分类（管理员）
 * @param {number} id - 分类ID
 * @returns {Promise}
 */
export function deleteCategoryAPI(id) {
  return del(`/categories/${id}`)
}

/**
 * 批量更新分类排序（拖拽排序时使用）
 * @param {Array<{id: number, sort_order: number}>} items - 同层级下所有节点的排序列表
 * @returns {Promise}
 */
export function resortCategoriesAPI(items) {
  return put('/categories/resort/batch', items)
}
