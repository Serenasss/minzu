# -*- coding: utf-8 -*-
"""
为所有书籍下载封面图片并更新数据库
使用 Picsum Photos (https://picsum.photos) 作为免费的图片来源
"""

import os
import sys
import uuid
import urllib.request
import urllib.error

# 添加项目根目录到 sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import text
from app.database import SessionLocal

# 上传目录
UPLOAD_BOOKS_DIR = os.path.join("app", "uploads", "books")

# 确保目录存在
os.makedirs(UPLOAD_BOOKS_DIR, exist_ok=True)

# 为每本书使用不同尺寸的图片，让封面看起来不同
# Picsum 使用 seed 参数可以生成不同的图片
IMAGE_WIDTH = 400
IMAGE_HEIGHT = 600


def download_image(url, filepath):
    """下载图片并保存到指定路径"""
    try:
        req = urllib.request.Request(
            url,
            headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
        )
        with urllib.request.urlopen(req, timeout=15) as response:
            data = response.read()
            if len(data) < 1000:  # 图片太小，可能无效
                return False
            with open(filepath, 'wb') as f:
                f.write(data)
            return True
    except Exception as e:
        print(f"    下载失败: {e}")
        return False


def main():
    db = SessionLocal()
    try:
        # 获取所有需要更新的书籍（cover_image 为 NULL 的）
        rows = db.execute(
            text("SELECT id, title FROM books WHERE cover_image IS NULL OR cover_image = ''")
        ).fetchall()

        if not rows:
            print("所有书籍已有封面图片，无需更新。")
            return

        print(f"找到 {len(rows)} 本需要更新封面的书籍\n")

        # 使用 Picsum 和 picsum 的 seed 生成不同的图片
        # Picsum: https://picsum.photos/seed/{seed}/{width}/{height}
        # 对于无法访问 picsum 的情况，也准备备选方案
        
        # 备用图片URL列表（直接使用不同图书相关的图片）
        # 使用不同的seed生成不同的随机图片
        seeds = [
            "book1", "library", "reading", "study", "knowledge",
            "education", "literature", "science", "history", "philosophy",
            "art", "novel", "textbook", "fiction", "magazine",
            "poetry", "biography", "fantasy", "mystery", "classic",
            "modern", "nature", "space", "technology"
        ]
        
        updated_count = 0
        failed_count = 0

        for i, row in enumerate(rows):
            book_id = row[0]
            book_title = row[1]
            
            # 使用不同的 seed 生成不同图片
            seed = seeds[i % len(seeds)]
            # 再加点随机性，让每张图更不同
            seed = f"{seed}-{book_id}"
            
            # Picsum URL
            picsum_url = f"https://picsum.photos/seed/{seed}/{IMAGE_WIDTH}/{IMAGE_HEIGHT}"
            
            # 文件名
            ext = ".jpg"
            unique_filename = f"{uuid.uuid4().hex}{ext}"
            file_path = os.path.join(UPLOAD_BOOKS_DIR, unique_filename)
            
            print(f"[{i+1}/{len(rows)}] 正在为「{book_title}」(ID={book_id}) 下载封面...")
            
            success = download_image(picsum_url, file_path)
            
            if success:
                # 更新数据库
                relative_path = f"books/{unique_filename}"
                db.execute(
                    text("UPDATE books SET cover_image = :cover WHERE id = :id"),
                    {"cover": relative_path, "id": book_id}
                )
                db.commit()
                print(f"    ✓ 已更新封面: {relative_path}")
                updated_count += 1
            else:
                print(f"    ✗ 下载失败，跳过")
                failed_count += 1

        print(f"\n========== 完成 ==========")
        print(f"成功更新: {updated_count} 本书")
        print(f"下载失败: {failed_count} 本书")
        print(f"共处理: {len(rows)} 本书")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
