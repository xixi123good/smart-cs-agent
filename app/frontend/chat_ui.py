"""Gradio 聊天演示界面"""
import gradio as gr
import httpx

API_BASE = "http://127.0.0.1:8000"

# 存储登录状态
_token = {"access_token": "", "user_id": ""}


def login(email: str, password: str) -> str:
    """登录获取token"""
    resp = httpx.post(f"{API_BASE}/api/auth/login", json={"email": email, "password": password})
    if resp.status_code == 200:
        data = resp.json()
        _token["access_token"] = data["access_token"]
        _token["user_id"] = data.get("user_id", "")
        return f"登录成功！角色: {data['role']}"
    return f"登录失败: {resp.json().get('detail', '未知错误')}"


def chat(message: str, history: list) -> str:
    """发送消息给Agent"""
    if not _token["access_token"]:
        return "请先在下方登录框中登录"
    headers = {"Authorization": f"Bearer {_token['access_token']}"}
    resp = httpx.post(
        f"{API_BASE}/api/chat/send",
        json={"message": message},
        headers=headers,
        timeout=60,
    )
    if resp.status_code == 200:
        data = resp.json()
        intent_label = {
            "knowledge": "📚知识问答",
            "service": "🔧业务操作",
            "escalation": "👤转人工",
            "chitchat": "💬闲聊",
        }.get(data.get("intent", ""), "🤖")
        return f"{data['answer']}\n\n---\n*{intent_label}*"
    return f"请求失败: {resp.status_code}"


# 构建界面
with gr.Blocks(title="智云科技 - 智能客服") as demo:
    gr.Markdown("# 🤖 智云科技智能客服\n基于 LangGraph + DeepSeek 的企业级 Agent 系统")

    chatbot = gr.ChatInterface(
        fn=chat,
        examples=["如何创建数据看板？", "退款政策是什么？", "帮我查一下订单状态", "转人工客服"],
    )

    with gr.Accordion("登录（首次使用需先登录）", open=False):
        email_input = gr.Textbox(label="邮箱", value="test@test.com")
        pwd_input = gr.Textbox(label="密码", type="password", value="test123456")
        login_btn = gr.Button("登录")
        login_status = gr.Textbox(label="状态", interactive=False)
        login_btn.click(login, inputs=[email_input, pwd_input], outputs=login_status)

if __name__ == "__main__":
    demo.launch(server_name="127.0.0.1", server_port=7860, theme=gr.themes.Soft())