import json
from typing import Dict, Any
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlmodel import Session, select
from database import UserAccount, AppRecord, create_db_and_tables, get_session

app = FastAPI(title="InStarKub Pro Backend API (Auth + Social + AI)")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()
    with next(get_session()) as session:
        demo_users = [
            {
                "email": "phayakhwai@instarkub.com",
                "username": "phayakhwai_farm",
                "password": "password123",
                "display_name": "ฟาร์มพญาควายงาม จ.อุทัยธานี",
                "bio": "ศูนย์อนุรักษ์ควายไทยสายประกวด พ่อพันธุ์เจ้าทองคำ 🐃🏆",
                "website": "instarkub.farm/phayakhwai",
                "avatar_url": "https://images.unsplash.com/photo-1545468800-85cc9bc6ecf7?w=300&q=80",
            },
            {
                "email": "tungkula@instarkub.com",
                "username": "tungkula_buffalo",
                "password": "password123",
                "display_name": "ฟาร์มควายยักษ์ทุ่งกุลา จ.ร้อยเอ็ด",
                "bio": "เลี้ยงควายวิถีธรรมชาติ ทุ่งหญ้ากว้างใหญ่ 🌿🐃",
                "website": "instarkub.farm/tungkula",
                "avatar_url": "https://images.unsplash.com/photo-1567899378494-47b22a2ae96a?w=300&q=80",
            },
            {
                "email": "lanna@instarkub.com",
                "username": "lanna_kwai_ngam",
                "password": "password123",
                "display_name": "ล้านนาควายงาม จ.เชียงราย",
                "bio": "สายพันธุ์ควายเผือกและควายดำโบราณ ภาคเหนือ 🏔️🐃",
                "website": "instarkub.farm/lanna",
                "avatar_url": "https://images.unsplash.com/photo-1504472478235-9bc48ba4d60f?w=300&q=80",
            },
        ]
        for u in demo_users:
            exists = session.exec(select(UserAccount).where(UserAccount.email == u["email"])).first()
            if not exists:
                session.add(UserAccount(**u))
        session.commit()

class RegisterRequest(BaseModel):
    email: str
    username: str
    password: str
    display_name: str

class LoginRequest(BaseModel):
    email: str
    password: str

@app.get("/")
def root():
    return {"status": "InStarKub Pro Backend พร้อมใช้งาน 100%!", "database": "instarkub_pro.db"}

@app.post("/api/auth/register")
def register_user(req: RegisterRequest, session: Session = Depends(get_session)):
    email_clean = req.email.strip().lower()
    username_clean = req.username.strip().lower()

    if len(req.password) < 6:
        raise HTTPException(status_code=400, detail="รหัสผ่านต้องมีอย่างน้อย 6 ตัวอักษร")

    if session.exec(select(UserAccount).where(UserAccount.email == email_clean)).first():
        raise HTTPException(status_code=400, detail="อีเมลนี้ถูกใช้งานแล้ว (1 อีเมลสมัครได้เพียง 1 บัญชีเท่านั้น)")

    if session.exec(select(UserAccount).where(UserAccount.username == username_clean)).first():
        raise HTTPException(status_code=400, detail="ชื่อผู้ใช้ (Username) นี้มีคนใช้แล้ว กรุณาเปลี่ยนชื่อใหม่")

    new_user = UserAccount(
        email=email_clean,
        username=username_clean,
        password=req.password,
        display_name=req.display_name.strip() or username_clean,
    )
    session.add(new_user)
    session.commit()
    session.refresh(new_user)
    return {
        "message": "สมัครสมาชิกสำเร็จ!",
        "user": {
            "id": new_user.id,
            "email": new_user.email,
            "username": new_user.username,
            "displayName": new_user.display_name,
            "bio": new_user.bio,
            "website": new_user.website,
            "avatarUrl": new_user.avatar_url,
            "kubPoints": new_user.kub_points,
        },
    }

@app.post("/api/auth/login")
def login_user(req: LoginRequest, session: Session = Depends(get_session)):
    email_clean = req.email.strip().lower()
    user = session.exec(select(UserAccount).where(UserAccount.email == email_clean)).first()
    if not user or user.password != req.password:
        raise HTTPException(status_code=401, detail="อีเมลหรือรหัสผ่านไม่ถูกต้อง")

    return {
        "message": "เข้าสู่ระบบสำเร็จ!",
        "user": {
            "id": user.id,
            "email": user.email,
            "username": user.username,
            "displayName": user.display_name,
            "bio": user.bio,
            "website": user.website,
            "avatarUrl": user.avatar_url,
            "kubPoints": user.kub_points,
        },
    }

@app.get("/api/users")
def list_users(session: Session = Depends(get_session)):
    users = session.exec(select(UserAccount)).all()
    return {
        "items": [
            {
                "id": u.id,
                "email": u.email,
                "username": u.username,
                "displayName": u.display_name,
                "bio": u.bio,
                "website": u.website,
                "avatarUrl": u.avatar_url,
                "kubPoints": u.kub_points,
            }
            for u in users
        ]
    }

@app.put("/api/users/{user_id}")
def update_user_profile(user_id: int, payload: Dict[str, Any], session: Session = Depends(get_session)):
    user = session.get(UserAccount, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="ไม่พบผู้ใช้งาน")
    if "displayName" in payload:
        user.display_name = payload["displayName"]
    if "bio" in payload:
        user.bio = payload["bio"]
    if "website" in payload:
        user.website = payload["website"]
    if "avatarUrl" in payload:
        user.avatar_url = payload["avatarUrl"]
    if "kubPoints" in payload:
        user.kub_points = payload["kubPoints"]
    session.add(user)
    session.commit()
    session.refresh(user)
    return {"message": "อัปเดตโปรไฟล์สำเร็จ!"}

@app.get("/api/{collection}")
def get_records(collection: str, session: Session = Depends(get_session)):
    records = session.exec(
        select(AppRecord)
        .where(AppRecord.collection == collection)
        .order_by(AppRecord.id.desc())
    ).all()
    result = []
    for r in records:
        item = json.loads(r.data_json)
        item["id"] = r.id
        result.append(item)
    return {"items": result}

@app.post("/api/{collection}")
def create_record(collection: str, payload: Dict[str, Any], session: Session = Depends(get_session)):
    new_record = AppRecord(
        collection=collection,
        data_json=json.dumps(payload, ensure_ascii=False),
    )
    session.add(new_record)
    session.commit()
    session.refresh(new_record)
    saved_item = json.loads(new_record.data_json)
    saved_item["id"] = new_record.id
    return {"message": "บันทึกสำเร็จ!", "item": saved_item}

@app.put("/api/{collection}/{record_id}")
def update_record(collection: str, record_id: int, payload: Dict[str, Any], session: Session = Depends(get_session)):
    record = session.get(AppRecord, record_id)
    if not record or record.collection != collection:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูล")
    record.data_json = json.dumps(payload, ensure_ascii=False)
    session.add(record)
    session.commit()
    session.refresh(record)
    updated_item = json.loads(record.data_json)
    updated_item["id"] = record.id
    return {"message": "อัปเดตสำเร็จ!", "item": updated_item}

@app.delete("/api/{collection}/{record_id}")
def delete_record(collection: str, record_id: int, session: Session = Depends(get_session)):
    record = session.get(AppRecord, record_id)
    if not record or record.collection != collection:
        raise HTTPException(status_code=404, detail="ไม่พบข้อมูล")
    session.delete(record)
    session.commit()
    return {"message": "ลบข้อมูลสำเร็จ!"}
