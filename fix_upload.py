import re, os

content = open('bookcycle-web/src/components/UploadImage.vue', 'r', encoding='utf-8-sig').read()
print('Read', len(content), 'chars')

# Remove auth store import
content = content.replace("import { useAuthStore } from '@/stores/auth'\n", '')

# Simple replacements
content = content.replace('const authStore = useAuthStore()\n', '')

# Remove uploadAction prop
content = content.replace("  uploadAction: {\n    type: String,\n    default: '',\n  },\n", '')

# Fix el-upload - remove auto-upload to server, use local mode instead
old_upload = """:action=\"computedAction\"
      :headers=\"uploadHeaders\"
      list-type=\"picture-card\"
      :accept=\"acceptStr\"
      :multiple=\"true\"
      :limit=\"max\"
      :file-list=\"fileList\"
      :before-upload=\"handleBeforeUpload\"
      :on-success=\"handleSuccess\"
      :on-error=\"handleError\"
      :on-remove=\"handleRemove\"
      :on-preview=\"handlePictureCardPreview\"
      :disabled=\"disabled\""""

new_upload = """action=\"\"
      list-type=\"picture-card\"
      :accept=\"acceptStr\"
      :multiple=\"true\"
      :limit=\"max\"
      :file-list=\"fileList\"
      :auto-upload=\"false\"
      :before-upload=\"handleBeforeUpload\"
      :on-change=\"handleFileChange\"
      :on-remove=\"handleRemove\"
      :on-preview=\"handlePictureCardPreview\"
      :disabled=\"disabled\""""

content = content.replace(old_upload, new_upload)

# Remove computed Action and uploadHeaders computed blocks
old_computed = """// 上传地址
const computedAction = computed(() => {
  return props.uploadAction || '/api/v1/books/upload-image'
})

// 自动附带 Authorization 头
const uploadHeaders = computed(() => {
  const headers = {}
  if (authStore.token) {
    headers['Authorization'] = `Bearer ${authStore.token}`
  }
  return headers
})

// 接受的文件类型字符串"""

new_computed = """// 接受的文件类型字符串"""

content = content.replace(old_computed, new_computed)

# Replace handleSuccess/handleError with handleFileChange
old_handlers = """// 上传成功
function handleSuccess(response, uploadFile) {
  // 期望后端返回图片路径
  const imgPath = response?.data || response?.url || response
  if (imgPath && typeof imgPath === 'string') {
    const updated = [...props.modelValue, imgPath]
    emit('update:modelValue', updated)
  }
}

// 上传失败
function handleError(error) {
  ElMessage.error(`图片上传失败: ${error?.message || '未知错误'}`)
}

// 删除图片"""

new_handlers = """// 文件选择变化
function handleFileChange(uploadFile) {
  if (uploadFile.status === 'ready') {
    const updated = [...props.modelValue, uploadFile.raw]
    emit('update:modelValue', updated)
  }
}

// 删除图片"""

content = content.replace(old_handlers, new_handlers)

# Update getFullUrl to handle blob: URLs
content = content.replace(
    "function getFullUrl(url) {\n  if (!url) return ''\n  if (url.startsWith('http://') || url.startsWith('https://')) return url\n  if (url.startsWith('/uploads/')) return url\n  return `/uploads/${url.replace(/^\//, '')}`\n}",
    """function getFullUrl(url) {
  if (!url) return ''
  if (url.startsWith('http://') || url.startsWith('https://')) return url
  if (url.startsWith('/uploads/')) return url
  if (url.startsWith('blob:')) return url
  return '/uploads/' + url.replace(/^\//, '')
}"""
)

with open('bookcycle-web/src/components/UploadImage.vue', 'w', encoding='utf-8') as f:
    f.write(content)
print('Done, new length:', len(content))
