"""E2E 端到端测试"""
import pytest
import httpx

BASE = "http://127.0.0.1:8000"


@pytest.fixture(scope="module")
def client():
    return httpx.Client(base_url=BASE, timeout=30)


@pytest.fixture(scope="module")
def auth_token(client):
    """注册+登录获取token"""
    # 注册（可能已存在，忽略错误）
    client.post("/api/auth/register", json={
        "email": "e2e@test.com", "password": "e2e123456",
        "full_name": "E2E测试", "role": "customer"
    })
    resp = client.post("/api/auth/login", json={
        "email": "e2e@test.com", "password": "e2e123456"
    })
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest.fixture(scope="module")
def headers(auth_token):
    return {"Authorization": f"Bearer {auth_token}"}


# --- 系统测试 ---

def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"


def test_ready(client):
    resp = client.get("/ready")
    assert resp.status_code == 200
    assert resp.json()["checks"]["database"] == "ok"


# --- 认证测试 ---

def test_register_and_login(client):
    # 先确保用户存在
    client.post("/api/auth/register", json={
        "email": "e2e_login@test.com", "password": "e2e123456",
        "full_name": "登录测试", "role": "customer"
    })
    resp = client.post("/api/auth/login", json={
        "email": "e2e_login@test.com", "password": "e2e123456"
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_unauthorized(client):
    resp = client.post("/api/chat/send", json={"message": "hi"})
    assert resp.status_code in (401, 403)


# --- 对话测试 ---

def test_chat_knowledge(client, headers):
    resp = client.post("/api/chat/send", json={"message": "退款政策是什么？"}, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "answer" in data
    assert len(data["answer"]) > 0


def test_chat_service(client, headers):
    resp = client.post("/api/chat/send", json={"message": "帮我查一下订单状态"}, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["intent"] == "service"


def test_chat_escalation(client, headers):
    resp = client.post("/api/chat/send", json={"message": "转人工客服"}, headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["intent"] == "escalation"


# --- 管理接口测试 ---

def test_admin_metrics_forbidden(client, headers):
    """普通用户不能访问管理接口"""
    resp = client.get("/api/admin/metrics", headers=headers)
    assert resp.status_code == 403


# --- 知识库测试 ---

def test_knowledge_list(client, headers):
    resp = client.get("/api/knowledge/documents", headers=headers)
    assert resp.status_code == 200