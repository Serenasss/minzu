import { get, post, put, del, upload } from './request'

/**
 * 发布书籍
 * @param {Object} data - 书籍信息
 * @returns {Promise}
 */
export function publishBookAPI(data) {
  return post('/books', data)
}

/**
 * 上传书籍图片
 * @param {number} bookId - 书籍ID
 * @param {FormData} formData - 包含文件的表单数据
 * @param {Function} onProgress - 上传进度回调
 * @returns {Promise}
 */
export function uploadBookImageAPI(bookId, formData, onProgress) {
  return upload(`/books/${bookId}/upload-image`, formData, onProgress)
}

/**
 * 获取公开书籍列表
 * @param {Object} params - { page, page_size, search, category_id, price_min, price_max, condition, tag_ids, sort }
 * @returns {Promise}
 */
export function getBooksAPI(params = {}) {
  return get('/books', params)
}

/**
 * 获取书籍详情
 * @param {number} id - 书籍ID
 * @returns {Promise}
 */
export function getBookDetailAPI(id) {
  return get(`/books/${id}`)
}

/**
 * 编辑书籍
 * @param {number} id - 书籍ID
 * @param {Object} data - 更新的书籍信息
 * @returns {Promise}
 */
export function updateBookAPI(id, data) {
  return put(`/books/${id}`, data)
}

/**
 * 删除/下架书籍
 * @param {number} id - 书籍ID
 * @returns {Promise}
 */
export function deleteBookAPI(id) {
  return del(`/books/${id}`)
}

/**
 * 获取我的书籍列表
 * @param {Object} params - { page, page_size, status }
 * @returns {Promise}
 */
export function getMyBooksAPI(params = {}) {
  return get('/books/my/list', params)
}

/**
 * 管理员获取所有书籍
 * @param {Object} params - { page, page_size, status }
 * @returns {Promise}
 */
export function getAdminBooksAPI(params = {}) {
  return get('/books/admin/all', params)
}

/**
 * 设置书籍标签
 * @param {number} id - 书籍ID
 * @param {number[]} tag_ids - 标签ID数组
 * @returns {Promise}
 */
export function setBookTagsAPI(id, tag_ids) {
  return put(`/books/${id}/tags`, { tag_ids })
}

/**
 * 搜索书籍
 * @param {Object} params - { q, mode, category_id, price_min, price_max, condition, tag_ids, sort, page, page_size }
 * @returns {Promise}
 */
export function searchBooksAPI(params = {}) {
  return get('/search', params)
}

/**
 * 获取搜索建议
 * @param {Object} params - { q }
 * @returns {Promise}
 */
export function getSearchSuggestionsAPI(params = {}) {
  return get('/search/suggestions', params)
}

