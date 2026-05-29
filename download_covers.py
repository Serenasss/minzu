# -*- coding: utf-8 -*-
import os, sys, uuid, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sqlalchemy import text
from app.database import SessionLocal

UPLOAD_DIR = os.path.join("app", "uploads", "books")
os.makedirs(UPLOAD_DIR, exist_ok=True)

db = SessionLocal()
try:
    rows = db.execute(text("SELECT id, title FROM books WHERE cover_image IS NULL OR cover_image = ''")).fetchall()
    print("Found %d books without covers" % len(rows))
    for i, (book_id, book_title) in enumerate(rows):
        seed = "book%d-%d" % (book_id, i)
        url = "https://picsum.photos/seed/%s/300/450" % seed
        fname = "%s.jpg" % uuid.uuid4().hex
        fpath = os.path.join(UPLOAD_DIR, fname)
        print("[%d/%d] Downloading cover for %s..." % (i+1, len(rows), book_title), end=" ")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
                if len(data) > 1000:
                    with open(fpath, "wb") as f:
                        f.write(data)
                    rpath = "books/%s" % fname
                    db.execute(text("UPDATE books SET cover_image = :cover WHERE id = :id"), {"cover": rpath, "id": book_id})
                    db.commit()
                    print("OK")
                else:
                    print("Small file (%d bytes)" % len(data))
        except Exception as e:
            print("Failed: %s" % e)
    print("Done!")
finally:
    db.close()
