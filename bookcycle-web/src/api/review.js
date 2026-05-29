import { get, post } from './request'

/**
 * 获取待审核书籍列表
 * @param {Object} params - { page, page_size }
 * @returns {Promise}
 */
export function getPendingReviewsAPI(params = {}) {
  return get('/review/pending', params)
}

/**
 * 审核通过
 * @param {number} id - 书籍ID
 * @param {string} [reason] - 备注原因
 * @returns {Promise}
 */
export function approveReviewAPI(id, reason) {
  return post(`/review/${id}/approve`, { action: 'approve', reason: reason || '' })
}

/**
 * 审核拒绝
 * @param {number} id - 书籍ID
 * @param {string} reason - 拒绝原因
 * @returns {Promise}
 */
export function rejectReviewAPI(id, reason) {
  return post(`/review/${id}/reject`, { action: 'reject', reason })
}

/**
 * 批量审核
 * @param {Object} data - { ids: number[], action: 'approve' | 'reject', reason?: string }
 * @returns {Promise}
 */
export function batchReviewAPI(data) {
  return post('/review/batch', { book_ids: data.ids, action: data.action, reason: data.reason })
}

/**
 * 获取审核统计
 * @returns {Promise}
 */
export function getReviewStatsAPI() {
  return get('/review/stats')
}

/**
 * 获取审核日志
 * @param {Object} params - { page, page_size }
 * @returns {Promise}
 */
export function getReviewLogsAPI(params = {}) {
  return get('/review/logs', params)
}

/**
 * 获取指定书籍的审核日志
 * @param {number} bookId - 书籍ID
 * @returns {Promise}
 */
export function getBookReviewLogsAPI(bookId) {
  return get(`/review/logs/${bookId}`)
}

