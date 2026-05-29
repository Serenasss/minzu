# -*- coding: utf-8 -*-
"""
BookCycle 数据填充脚本
- 创建 5 个用户（1 个管理员 + 4 个普通用户）
- 创建 20 本已审核通过的书籍（由不同用户发布）
- 创建基础分类数据
"""

import sys
import os
from datetime import datetime, timedelta
import random

# 添加项目根目录到 sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app.models import User, Book, Category, ReviewLog
from app.core.security import hash_password
from sqlalchemy import func


def seed():
    db = SessionLocal()

    try:
        # ==================== 1. 创建用户 ====================
        print("正在创建用户...")

        # 检查用户是否已存在
        existing_admin = db.query(User).filter(User.phone == "13800000001").first()
        if existing_admin:
            print("用户已存在，跳过用户创建")
        else:
            users_data = [
                {"phone": "13800000001", "password": "admin123", "nickname": "管理员小张", "role": "admin", "credit_score": 100},
                {"phone": "13800000002", "password": "123456", "nickname": "小明爱读书", "role": "user", "credit_score": 95},
                {"phone": "13800000003", "password": "123456", "nickname": "二手书达人", "role": "user", "credit_score": 90},
                {"phone": "13800000004", "password": "123456", "nickname": "校园书虫", "role": "user", "credit_score": 88},
                {"phone": "13800000005", "password": "123456", "nickname": "毕业清仓", "role": "user", "credit_score": 85},
                {"phone": "13800000006", "password": "123456", "nickname": "书香门第", "role": "user", "credit_score": 92},
            ]

            for u in users_data:
                user = User(
                    phone=u["phone"],
                    password_hash=hash_password(u["password"]),
                    nickname=u["nickname"],
                    role=u["role"],
                    credit_score=u["credit_score"],
                    is_active=True,
                    created_at=datetime.now() - timedelta(days=random.randint(1, 60)),
                )
                db.add(user)
            db.commit()
            print(f"  ✓ 已创建 {len(users_data)} 个用户")

        # 获取所有用户
        users = db.query(User).all()
        admin = db.query(User).filter(User.role == "admin").first()
        normal_users = [u for u in users if u.role == "user"]

        # ==================== 2. 创建分类 ====================
        print("\n正在创建分类...")
        existing_cats = db.query(Category).count()
        if existing_cats > 0:
            print("分类已存在，跳过分类创建")
        else:
            categories_data = [
                {"name": "计算机", "slug": "computer", "icon": "💻", "sort_order": 1},
                {"name": "文学", "slug": "literature", "icon": "📚", "sort_order": 2},
                {"name": "教辅", "slug": "education", "icon": "📖", "sort_order": 3},
                {"name": "外语", "slug": "foreign-lang", "icon": "🌍", "sort_order": 4},
                {"name": "考试", "slug": "exam", "icon": "📝", "sort_order": 5},
                {"name": "经济", "slug": "economics", "icon": "📊", "sort_order": 6},
                {"name": "管理", "slug": "management", "icon": "🏢", "sort_order": 7},
                {"name": "社科", "slug": "social-science", "icon": "🏛️", "sort_order": 8},
                {"name": "自然科学", "slug": "natural-science", "icon": "🔬", "sort_order": 9},
                {"name": "艺术", "slug": "art", "icon": "🎨", "sort_order": 10},
                {"name": "生活", "slug": "lifestyle", "icon": "☕", "sort_order": 11},
                {"name": "其他", "slug": "other", "icon": "📦", "sort_order": 12},
            ]
            for c in categories_data:
                cat = Category(
                    name=c["name"],
                    slug=c["slug"],
                    icon=c["icon"],
                    sort_order=c["sort_order"],
                    is_active=True,
                )
                db.add(cat)
            db.commit()
            print(f"  ✓ 已创建 {len(categories_data)} 个分类")

        # ==================== 3. 创建 20 本书籍 ====================
        print("\n正在创建书籍数据...")

        existing_books_count = db.query(Book).count()
        if existing_books_count >= 20:
            print(f"已有 {existing_books_count} 本书，跳过书籍创建")
            return

        now = datetime.now()
        categories_list = ["计算机", "文学", "教辅", "外语", "考试", "经济", "管理", "社科", "自然科学", "艺术", "生活", "其他"]
        conditions_list = ["全新", "几乎全新", "良好", "一般", "较差"]

        books_data = [
            # 计算机类
            {
                "title": "Python编程：从入门到实践",
                "author": "Eric Matthes",
                "isbn": "9787115546081",
                "category": "计算机",
                "original_price": 89.0,
                "price": 45.0,
                "condition": "良好",
                "description": "零基础学Python的最佳入门书籍，内容清晰易懂，代码示例丰富，仅翻阅了几章，几乎全新。",
                "seller_idx": 0,
            },
            {
                "title": "算法导论（原书第3版）",
                "author": "Thomas H. Cormen",
                "isbn": "9787111407010",
                "category": "计算机",
                "original_price": 128.0,
                "price": 60.0,
                "condition": "良好",
                "description": "计算机算法的经典教材，考研必备，书页有少量笔记划线，不影响阅读。",
                "seller_idx": 0,
            },
            {
                "title": "深入理解计算机系统（原书第3版）",
                "author": "Randal E. Bryant",
                "isbn": "9787111544937",
                "category": "计算机",
                "original_price": 139.0,
                "price": 70.0,
                "condition": "一般",
                "description": "CSAPP经典之作，封面有些磨损，内页干净无笔记。",
                "seller_idx": 1,
            },
            {
                "title": "数据库系统概论（第5版）",
                "author": "王珊",
                "isbn": "9787040406641",
                "category": "计算机",
                "original_price": 45.0,
                "price": 18.0,
                "condition": "较差",
                "description": "本科教材，书角有折痕，但内容完整无缺页。",
                "seller_idx": 2,
            },
            # 文学类
            {
                "title": "百年孤独",
                "author": "加西亚·马尔克斯",
                "isbn": "9787544253994",
                "category": "文学",
                "original_price": 55.0,
                "price": 25.0,
                "condition": "全新",
                "description": "全新未拆封，买重复了，低价转让。",
                "seller_idx": 1,
            },
            {
                "title": "活着",
                "author": "余华",
                "isbn": "9787530215319",
                "category": "文学",
                "original_price": 35.0,
                "price": 15.0,
                "condition": "几乎全新",
                "description": "只读了一遍，非常感人，值得收藏。",
                "seller_idx": 2,
            },
            {
                "title": "三体（全三册）",
                "author": "刘慈欣",
                "isbn": "9787536692930",
                "category": "文学",
                "original_price": 93.0,
                "price": 40.0,
                "condition": "良好",
                "description": "中国科幻巅峰之作，三册均有少量阅读痕迹。",
                "seller_idx": 3,
            },
            {
                "title": "人类简史：从动物到上帝",
                "author": "尤瓦尔·赫拉利",
                "isbn": "9787508660752",
                "category": "社科",
                "original_price": 68.0,
                "price": 30.0,
                "condition": "良好",
                "description": "改变世界观的奇书，值得每个人阅读。",
                "seller_idx": 0,
            },
            # 教辅类
            {
                "title": "高等数学（第七版）上册",
                "author": "同济大学数学系",
                "isbn": "9787040396638",
                "category": "教辅",
                "original_price": 46.0,
                "price": 15.0,
                "condition": "一般",
                "description": "大学必备高数教材，有大量笔记和习题答案。",
                "seller_idx": 3,
            },
            {
                "title": "考研英语词汇（乱序版）",
                "author": "俞敏洪",
                "isbn": "9787510095049",
                "category": "考试",
                "original_price": 58.0,
                "price": 22.0,
                "condition": "良好",
                "description": "考研必备词汇书，已过一遍，重点单词有标记。",
                "seller_idx": 1,
            },
            {
                "title": "肖秀荣考研政治1000题",
                "author": "肖秀荣",
                "isbn": "9787515023184",
                "category": "考试",
                "original_price": 69.8,
                "price": 30.0,
                "condition": "几乎全新",
                "description": "2024版，只做了前两章，后面全新。",
                "seller_idx": 4,
            },
            # 外语类
            {
                "title": "新概念英语2（实践与进步）",
                "author": "亚历山大",
                "isbn": "9787560042057",
                "category": "外语",
                "original_price": 38.0,
                "price": 12.0,
                "condition": "良好",
                "description": "经典英语教材，适合自学巩固语法。",
                "seller_idx": 2,
            },
            {
                "title": "日语零基础入门",
                "author": "日语学习编辑部",
                "isbn": "9787568200639",
                "category": "外语",
                "original_price": 42.0,
                "price": 18.0,
                "condition": "全新",
                "description": "买来想学日语的，结果没时间学，全新未用。",
                "seller_idx": 4,
            },
            # 经济管理类
            {
                "title": "经济学原理（微观经济学分册）",
                "author": "曼昆",
                "isbn": "9787301256909",
                "category": "经济",
                "original_price": 88.0,
                "price": 35.0,
                "condition": "良好",
                "description": "入门级经济学经典教材，通俗易懂。",
                "seller_idx": 0,
            },
            {
                "title": "MBA教不了的创富课",
                "author": "老雕",
                "isbn": "9787508646435",
                "category": "管理",
                "original_price": 39.0,
                "price": 16.0,
                "condition": "几乎全新",
                "description": "创业思维启蒙书，读起来很轻松。",
                "seller_idx": 3,
            },
            # 自然科学
            {
                "title": "时间简史",
                "author": "史蒂芬·霍金",
                "isbn": "9787535732309",
                "category": "自然科学",
                "original_price": 45.0,
                "price": 20.0,
                "condition": "良好",
                "description": "探索宇宙奥秘的科普经典。",
                "seller_idx": 4,
            },
            {
                "title": "上帝掷骰子吗？",
                "author": "曹天元",
                "isbn": "9787559630612",
                "category": "自然科学",
                "original_price": 59.0,
                "price": 28.0,
                "condition": "全新",
                "description": "量子物理史话，中国最好的科普书之一。",
                "seller_idx": 1,
            },
            # 艺术生活类
            {
                "title": "写给大家的西方美术史",
                "author": "蒋勋",
                "isbn": "9787540481773",
                "category": "艺术",
                "original_price": 68.0,
                "price": 30.0,
                "condition": "良好",
                "description": "图文并茂的艺术入门书，印刷精美。",
                "seller_idx": 2,
            },
            {
                "title": "断舍离",
                "author": "山下英子",
                "isbn": "9787549640331",
                "category": "生活",
                "original_price": 32.0,
                "price": 10.0,
                "condition": "一般",
                "description": "极简生活理念，让你的生活更清爽。",
                "seller_idx": 4,
            },
            {
                "title": "小王子（中英双语版）",
                "author": "安托万·德·圣-埃克苏佩里",
                "isbn": "9787544291163",
                "category": "文学",
                "original_price": 28.0,
                "price": 8.0,
                "condition": "较差",
                "description": "经典童话，双语对照学习英语，书页略有泛黄。",
                "seller_idx": 3,
            },
        ]

        # 对书籍进行随机排序，使创建时间看起来更自然
        random.shuffle(books_data)

        created_count = 0
        for i, b in enumerate(books_data):
            # 确定卖家
            seller = normal_users[b["seller_idx"] % len(normal_users)]

            # 随机生成创建时间（最近 30 天）
            days_ago = random.randint(0, 30)
            hours_ago = random.randint(0, 23)
            created_at = now - timedelta(days=days_ago, hours=hours_ago)
            updated_at = created_at + timedelta(hours=random.randint(1, 12))

            # 随机浏览量
            view_count = random.randint(0, 500)

            # 生成随机 ISBN（如果没有提供）
            isbn = b.get("isbn")
            if not isbn:
                isbn = "978" + str(random.randint(1000000000, 9999999999))

            book = Book(
                seller_id=seller.id,
                title=b["title"],
                author=b["author"],
                isbn=isbn,
                category=b["category"],
                original_price=b["original_price"],
                price=b["price"],
                condition=b["condition"],
                description=b.get("description", ""),
                status="approved",
                view_count=view_count,
                created_at=created_at,
                updated_at=updated_at,
                reviewed_at=created_at + timedelta(hours=random.randint(1, 6)),
                reviewer_id=admin.id,
                review_reason="审核通过",
            )
            db.add(book)
            db.flush()

            # 添加审核日志
            review_log = ReviewLog(
                book_id=book.id,
                reviewer_id=admin.id,
                action="approve",
                status_from="pending",
                status_to="approved",
                reason="审核通过",
                created_at=created_at + timedelta(hours=1),
            )
            db.add(review_log)
            created_count += 1

        db.commit()
        print(f"  ✓ 已创建 {created_count} 本已审核通过的书籍")

        # ==================== 4. 打印统计信息 ====================
        print("\n========== 数据统计 ==========")
        print(f"用户数: {db.query(User).count()}")
        print(f"分类数: {db.query(Category).count()}")
        print(f"书籍数: {db.query(Book).count()}")
        approved = db.query(Book).filter(Book.status == "approved").count()
        pending = db.query(Book).filter(Book.status == "pending").count()
        print(f"  - 已审核: {approved}")
        print(f"  - 待审核: {pending}")
        print(f"审核日志: {db.query(ReviewLog).count()}")
        print("==============================")
        print("\n✅ 数据填充完成！")

    except Exception as e:
        db.rollback()
        print(f"\n❌ 错误: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed()
