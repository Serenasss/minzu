// 书籍状态
export const BOOK_STATUS = {
  PENDING: 'pending',
  APPROVED: 'approved',
  REJECTED: 'rejected',
  SOLD: 'sold',
}

// 状态中文映射
export const STATUS_MAP = {
  [BOOK_STATUS.PENDING]: '待审核',
  [BOOK_STATUS.APPROVED]: '已通过',
  [BOOK_STATUS.REJECTED]: '已拒绝',
  [BOOK_STATUS.SOLD]: '已售出',
}

// 状态标签类型
export const STATUS_TYPE_MAP = {
  [BOOK_STATUS.PENDING]: 'warning',
  [BOOK_STATUS.APPROVED]: 'success',
  [BOOK_STATUS.REJECTED]: 'danger',
  [BOOK_STATUS.SOLD]: 'info',
}

// 成色选项
export const CONDITIONS = [
  { label: '全新', value: '全新' },
  { label: '几乎全新', value: '几乎全新' },
  { label: '良好', value: '良好' },
  { label: '一般', value: '一般' },
  { label: '较差', value: '较差' },
]

// 成色标签颜色映射
export const CONDITION_COLORS = {
  '全新': '',
  '几乎全新': 'success',
  '良好': 'primary',
  '一般': 'warning',
  '较差': 'danger',
}

// 排序选项
export const SORT_OPTIONS = [
  { label: '最新发布', value: 'created_at' },
  { label: '价格从低到高', value: 'price_asc' },
  { label: '价格从高到低', value: 'price_desc' },
  { label: '最多浏览', value: 'views' },
]

// 用户角色
export const ROLES = {
  USER: 'user',
  ADMIN: 'admin',
}

// 每页条数
export const PAGE_SIZES = [12, 24, 36, 48]

// 默认分页大小
export const DEFAULT_PAGE_SIZE = 12

// 图片上传大小限制 (5MB)
export const MAX_IMAGE_SIZE = 5 * 1024 * 1024

// 支持的图片格式
export const ACCEPTED_IMAGE_TYPES = ['.jpg', '.jpeg', '.png', '.gif', '.webp']
