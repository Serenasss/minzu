-- ============================================================
-- BookCycle 数据库迁移 SQL
-- 版本: 2.0 — 新增审核流程
-- ============================================================

-- 1. 新增审核相关字段
ALTER TABLE books
  ADD COLUMN review_reason VARCHAR(500) DEFAULT NULL COMMENT '最新审核意见',
  ADD COLUMN reviewed_at DATETIME DEFAULT NULL COMMENT '最后审核时间',
  ADD COLUMN reviewer_id INT DEFAULT NULL COMMENT '最后审核人 ID',
  ADD FOREIGN KEY (reviewer_id) REFERENCES users(id);

-- 2. 将现有 active 的书籍批量迁移为 approved（假定已上架的都已审核通过）
UPDATE books SET status = 'approved' WHERE status = 'active' AND deleted_at IS NULL;

-- 3. 修改 status 字段默认值并确保支持新枚举值
ALTER TABLE books MODIFY COLUMN status VARCHAR(20) DEFAULT 'pending' COMMENT '状态：pending/approved/rejected/sold/deleted';

-- 4. 创建审核日志表
CREATE TABLE IF NOT EXISTS review_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    book_id INT NOT NULL,
    reviewer_id INT NOT NULL,
    action VARCHAR(20) NOT NULL COMMENT '操作类型：approve/reject/submit/edit/delete',
    status_from VARCHAR(20) NOT NULL COMMENT '变更前状态',
    status_to VARCHAR(20) NOT NULL COMMENT '变更后状态',
    reason TEXT DEFAULT NULL COMMENT '审核意见/操作备注',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    FOREIGN KEY (book_id) REFERENCES books(id) ON DELETE CASCADE,
    FOREIGN KEY (reviewer_id) REFERENCES users(id),
    INDEX idx_review_logs_book_created (book_id, created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='审核日志表';
