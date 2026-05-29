<template>
  <el-card
    class="book-card"
    :body-style="{ padding: '0px' }"
    shadow="hover"
    @click="goToDetail"
  >
    <div class="card-image">
      <el-image
        :src="coverUrl"
        fit="cover"
        class="book-cover"
        lazy
        :preview-src-list="[coverUrl]"
      >
        <template #error>
          <div class="image-placeholder">
            <el-icon :size="40" color="#c0c4cc"><PictureFilled /></el-icon>
          </div>
        </template>
      </el-image>
      <el-tag
        v-if="book.condition"
        :type="conditionColor"
        size="small"
        class="condition-tag"
      >
        {{ book.condition }}
      </el-tag>
    </div>
    <div class="card-body">
      <h3 class="book-title" :title="book.title">{{ book.title }}</h3>
      <p class="book-author" v-if="book.author">{{ book.author }}</p>
      <div class="price-row">
        <span class="price">¥{{ formatPrice(book.price) }}</span>
        <span v-if="book.original_price && book.original_price > book.price" class="original-price">
          ¥{{ formatPrice(book.original_price) }}
        </span>
      </div>
      <div class="card-footer">
        <el-tag
          v-if="book.status && showStatus"
          :type="statusType"
          size="small"
        >
          {{ statusLabel }}
        </el-tag>
        <span v-if="book.seller_nickname" class="seller-name">
          <el-icon size="12"><User /></el-icon>
          {{ book.seller_nickname }}
        </span>
      </div>
    </div>
  </el-card>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { formatPrice } from '@/utils/format'
import { STATUS_MAP, STATUS_TYPE_MAP, CONDITION_COLORS } from '@/utils/constants'

const props = defineProps({
  book: {
    type: Object,
    required: true,
  },
  showStatus: {
    type: Boolean,
    default: false,
  },
})

const emit = defineEmits(['click'])
const router = useRouter()

const coverUrl = computed(() => {
  if (props.book.cover_image) {
    if (props.book.cover_image.startsWith('http')) {
      return props.book.cover_image
    }
    return `/uploads/${props.book.cover_image.replace(/^\//, '')}`
  }
  if (props.book.images && props.book.images.length > 0) {
    const img = props.book.images[0]
    if (img.startsWith('http')) return img
    return `/uploads/${img.replace(/^\//, '')}`
  }
  return ''
})

const conditionColor = computed(() => {
  return CONDITION_COLORS[props.book.condition] || ''
})

const statusType = computed(() => {
  return STATUS_TYPE_MAP[props.book.status] || ''
})

const statusLabel = computed(() => {
  return STATUS_MAP[props.book.status] || props.book.status
})

function goToDetail() {
  emit('click', props.book)
  router.push(`/books/${props.book.id}`)
}
</script>

<style lang="scss" scoped>
.book-card {
  cursor: pointer;
  border-radius: 8px;
  overflow: hidden;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  }

  .card-image {
    position: relative;
    width: 100%;
    height: 200px;
    overflow: hidden;
    background: #f5f7fa;

    .book-cover {
      width: 100%;
      height: 100%;
      transition: transform 0.3s ease;
    }

    .image-placeholder {
      display: flex;
      align-items: center;
      justify-content: center;
      width: 100%;
      height: 100%;
      background: #f5f7fa;
    }

    .condition-tag {
      position: absolute;
      top: 8px;
      right: 8px;
    }
  }

  &:hover .card-image .book-cover {
    transform: scale(1.05);
  }

  .card-body {
    padding: 12px;

    .book-title {
      font-size: 15px;
      font-weight: 600;
      color: #303133;
      margin: 0 0 4px;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
      text-overflow: ellipsis;
      line-height: 1.4;
      min-height: 42px;
    }

    .book-author {
      font-size: 12px;
      color: #909399;
      margin: 0 0 8px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .price-row {
      display: flex;
      align-items: baseline;
      margin-bottom: 8px;

      .price {
        font-size: 18px;
        font-weight: 700;
        color: #f56c6c;
      }

      .original-price {
        font-size: 12px;
        color: #c0c4cc;
        text-decoration: line-through;
        margin-left: 6px;
      }
    }

    .card-footer {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .seller-name {
        font-size: 12px;
        color: #909399;
        display: flex;
        align-items: center;
        gap: 2px;
      }
    }
  }
}
</style>
