<template>
  <div class="upload-image">
    <div class="upload-tip" v-if="imageList.length > 0">
      <span>已选择 {{ imageList.length }} 张图片（最多 {{ max }} 张）</span>
      <el-button size="small" type="danger" text @click="handleClearAll">
        清空全部
      </el-button>
    </div>

    <el-upload
      ref="uploadRef"
      action=""
      list-type="picture-card"
      :accept="acceptStr"
      :multiple="true"
      :limit="max"
      :file-list="fileList"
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
            v-if="isImageUrl(file.url)"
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
import { ref, computed } from 'vue'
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
})

const emit = defineEmits(['update:modelValue'])

const uploadRef = ref(null)
const previewVisible = ref(false)
const previewUrl = ref('')

const acceptStr = 'image/jpeg,image/png,image/webp'

const fileList = computed(() => {
  return props.modelValue.map((url, index) => ({
    uid: '-',
    name: (typeof url === 'string' ? url.split('/').pop() : 'image-') || 'image-',
    url: getFullUrl(typeof url === 'string' ? url : ''),
    status: 'success',
  }))
})

const imageList = computed(() => props.modelValue)

function isImageUrl(url) {
  if (!url) return false
  return /\.(jpe?g|png|webp)$/i.test(url)
}

function getFullUrl(url) {
  if (!url) return ''
  if (url.startsWith('http://') || url.startsWith('https://')) return url
  if (url.startsWith('/uploads/')) return url
  if (url.startsWith('blob:')) return url
  return '/uploads/' + url.replace(/^\//, '')
}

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
  if (uploadFile.status === 'ready') {
    const updated = [...props.modelValue, uploadFile.raw]
    emit('update:modelValue', updated)
  }
}

function handleRemove(file) {
  const fileUrl = file.url || (file.response && file.response.data) || file.name
  const updated = props.modelValue.filter((url) => {
    const fullUrl = getFullUrl(typeof url === 'string' ? url : '')
    return fullUrl !== fileUrl && url !== fileUrl && url !== file.name
  })
  emit('update:modelValue', updated)
}

function handlePictureCardPreview(file) {
  previewUrl.value = file.url
  previewVisible.value = true
}

function handleClearAll() {
  emit('update:modelValue', [])
  if (uploadRef.value) {
    uploadRef.value.clearFiles()
  }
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
