<template>
  <div class="upload-image">
    <div class="upload-tip" v-if="uploadedUrls.length > 0">
      <span>已上传 {{ uploadedUrls.length }} 张图片（最多 {{ max }} 张）</span>
      <el-button size="small" type="danger" text @click="handleClearAll">
        清空全部
      </el-button>
    </div>

    <el-upload
      ref="uploadRef"
      list-type="picture-card"
      :accept="acceptStr"
      :multiple="true"
      :limit="max"
      :file-list="displayList"
      :auto-upload="false"
      :before-upload="handleBeforeUpload"
      :on-change="handleFileChange"
      :on-remove="handleRemove"
      :on-preview="handlePictureCardPreview"
      :disabled="disabled"
    >
      <el-icon :size="28"><Plus /></el-icon>
      <template #file="{ file }">
        <div class="upload-item">
          <img
            v-if="file.url"
            class="el-upload-list__item-thumbnail"
            :src="file.url"
            alt=""
          />
          <span v-else class="el-upload-list__item-name">{{ file.name }}</span>
          <span class="el-upload-list__item-actions">
            <span class="el-upload-list__item-preview" @click="handlePictureCardPreview(file)">
              <el-icon><ZoomIn /></el-icon>
            </span>
            <span
              v-if="!disabled"
              class="el-upload-list__item-delete"
              @click="handleRemove(file)"
            >
              <el-icon><Delete /></el-icon>
            </span>
          </span>
        </div>
      </template>
    </el-upload>

    <el-dialog v-model="previewVisible" title="图片预览" width="600px">
      <img v-if="previewUrl" :src="previewUrl" class="preview-img" alt="预览图片" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { MAX_IMAGE_SIZE } from '@/utils/constants'

const props = defineProps({
  modelValue: {
    type: Array,
    default: () => [],
  },
  max: {
    type: Number,
    default: 5,
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  uploadAction: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['update:modelValue'])

const uploadRef = ref(null)
const previewVisible = ref(false)
const previewUrl = ref('')

const uploadedUrls = ref([])
const pendingFiles = ref([])

watch(() => props.modelValue, (val) => {
  if (Array.isArray(val)) {
    uploadedUrls.value = val.filter(item => typeof item === 'string')
  }
}, { immediate: true })

const displayList = computed(() => {
  const items = []
  uploadedUrls.value.forEach((url, i) => {
    items.push({
      uid: `-url-${i}`,
      name: url.split('/').pop() || 'image-' + i,
      url: getFullUrl(url),
      status: 'success',
    })
  })
  pendingFiles.value.forEach((file, i) => {
    items.push({
      uid: '-file-' + Date.now() + '-' + i,
      name: file.name,
      raw: file,
      url: URL.createObjectURL(file),
      status: 'ready',
      size: file.size,
    })
  })
  return items
})

const acceptStr = 'image/jpeg,image/png,image/webp'

function getFullUrl(url) {
  if (!url) return ''
  if (url.startsWith('http://') || url.startsWith('https://')) return url
  if (url.startsWith('/uploads/')) return url
  return '/uploads/' + url.replace(/^\//, '')
}

function getPendingFiles() {
  return [...pendingFiles.value]
}

function clearFiles() {
  pendingFiles.value = []
  uploadedUrls.value = []
  uploadRef.value?.clearFiles()
  emit('update:modelValue', [])
}

defineExpose({ getPendingFiles, clearFiles })

function handleBeforeUpload(file) {
  const isImage = file.type === 'image/jpeg' || file.type === 'image/png' || file.type === 'image/webp'
  if (!isImage) {
    ElMessage.error('仅支持 JPG/PNG/WebP 格式的图片')
    return false
  }
  const isLt5M = file.size <= MAX_IMAGE_SIZE
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB')
    return false
  }
  return true
}

function handleFileChange(uploadFile) {
  if (uploadFile.status === 'ready' && uploadFile.raw) {
    const exists = pendingFiles.value.some(f => f.name === uploadFile.raw.name && f.size === uploadFile.raw.size)
    if (!exists) {
      pendingFiles.value.push(uploadFile.raw)
      emit('update:modelValue', [...uploadedUrls.value])
    }
  }
}

function handleRemove(file) {
  if (file.raw) {
    pendingFiles.value = pendingFiles.value.filter(f => f !== file.raw && f.name !== file.name)
  } else {
    const url = file.url || ''
    uploadedUrls.value = uploadedUrls.value.filter(u => {
      const full = getFullUrl(u)
      return full !== url && u !== url && u !== file.name
    })
    emit('update:modelValue', [...uploadedUrls.value])
  }
}

function handlePictureCardPreview(file) {
  previewUrl.value = file.url
  previewVisible.value = true
}

function handleClearAll() {
  clearFiles()
}
</script>

<style lang="scss" scoped>
.upload-image {
  .upload-tip {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    color: #909399;
    font-size: 13px;
  }
  :deep(.el-upload--picture-card) {
    width: 120px;
    height: 120px;
    line-height: 120px;
  }
  :deep(.el-upload-list--picture-card) {
    .el-upload-list__item {
      width: 120px;
      height: 120px;
    }
  }
  .upload-item {
    position: relative;
    width: 100%;
    height: 100%;
    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
  }
  .preview-img {
    width: 100%;
    max-height: 500px;
    object-fit: contain;
  }
}
</style>
