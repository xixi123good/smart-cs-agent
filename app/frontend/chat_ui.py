"""智云科技智能客服 - 高级演示界面"""
import gradio as gr
import httpx

API_BASE = "http://127.0.0.1:8000"

# ─── 全局状态 ───────────────────────────────────────────
_state = {
    "access_token": "",
    "user_id": "",
    "role": "",
    "email": "",
    "logged_in": False,
}

# ─── 自定义 CSS ─────────────────────────────────────────
CUSTOM_CSS = """
/* 整体背景 */
.gradio-container {
    background: linear-gradient(160deg, #f0f2f8 0%, #e4e9f5 50%, #f5f0fa 100%) !important;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif !important;
}

/* 顶部品牌栏 */
#brand-header {
    background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #9333ea 100%);
    border-radius: 20px;
    padding: 24px 36px;
    margin-bottom: 12px;
    box-shadow: 0 12px 40px rgba(79, 70, 229, 0.3), inset 0 1px 0 rgba(255,255,255,0.1);
    position: relative;
    overflow: hidden;
}
#brand-header::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -20%;
    width: 300px;
    height: 300px;
    background: radial-gradient(circle, rgba(255,255,255,0.08) 0%, transparent 70%);
    border-radius: 50%;
}
#brand-header h1 {
    color: white !important;
    font-size: 1.6em;
    margin: 0;
    font-weight: 700;
    letter-spacing: -0.5px;
}
#brand-header p {
    color: rgba(255,255,255,0.75) !important;
    margin: 6px 0 0 0;
    font-size: 0.88em;
    font-weight: 400;
}

/* 侧边栏 */
#sidebar {
    background: rgba(255,255,255,0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    padding: 20px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.06);
    border: 1px solid rgba(255,255,255,0.8);
}

/* 聊天区域 */
#chat-panel {
    background: rgba(255,255,255,0.95);
    backdrop-filter: blur(10px);
    border-radius: 20px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.06);
    border: 1px solid rgba(255,255,255,0.8);
    padding: 12px;
}

/* 聊天区域背景 */
#chatbot {
    background: linear-gradient(180deg, #f8f9fe 0%, #f3f4fb 100%) !important;
    border-radius: 16px !important;
    border: 1px solid #eef0f8 !important;
}

/* 用户消息气泡 */
#chatbot .bubble.user,
#chatbot .message.user .message-content {
    background: linear-gradient(135deg, #818cf8, #a78bfa) !important;
    color: white !important;
    border-radius: 20px 20px 6px 20px !important;
    box-shadow: 0 4px 16px rgba(129, 140, 248, 0.3) !important;
    padding: 14px 18px !important;
    font-size: 0.92em !important;
    font-weight: 500 !important;
    line-height: 1.6 !important;
    text-shadow: 0 1px 2px rgba(0,0,0,0.08) !important;
}

/* 机器人消息气泡 */
#chatbot .message.bot .message-content {
    background: white !important;
    border: 1px solid #e8eaf6 !important;
    border-radius: 20px 20px 20px 6px !important;
    box-shadow: 0 2px 12px rgba(0,0,0,0.04) !important;
    padding: 16px 20px !important;
    font-size: 0.92em !important;
    line-height: 1.7 !important;
    color: #1e293b !important;
}

/* 意图标签 pill 样式 */
#chatbot .message.bot .message-content em {
    display: inline-block;
    background: linear-gradient(135deg, #eef2ff, #f5f3ff);
    border: 1px solid #e0e7ff;
    border-radius: 20px;
    padding: 3px 12px;
    font-size: 0.8em;
    font-style: normal;
    color: #4f46e5;
    margin-top: 8px;
}

/* 消息间距 */
#chatbot .message {
    margin-bottom: 12px !important;
}

/* 快捷按钮 */
.quick-btn button {
    border-radius: 24px !important;
    border: 1.5px solid #c7d2fe !important;
    color: #4f46e5 !important;
    background: linear-gradient(135deg, #ffffff, #f8f7ff) !important;
    font-size: 0.82em !important;
    font-weight: 500 !important;
    padding: 8px 16px !important;
    transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1) !important;
    box-shadow: 0 2px 8px rgba(79, 70, 229, 0.06) !important;
}
.quick-btn button:hover {
    background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
    color: white !important;
    border-color: transparent !important;
    box-shadow: 0 6px 20px rgba(79, 70, 229, 0.3) !important;
    transform: translateY(-2px) !important;
}

/* 发送按钮 */
#send-btn {
    background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
    border: none !important;
    border-radius: 14px !important;
    color: white !important;
    font-weight: 600 !important;
    font-size: 0.95em !important;
    box-shadow: 0 4px 16px rgba(79, 70, 229, 0.3) !important;
    transition: all 0.2s ease !important;
}
#send-btn:hover {
    box-shadow: 0 6px 24px rgba(79, 70, 229, 0.4) !important;
    transform: translateY(-1px) !important;
}

/* 输入框 */
#msg-input textarea {
    border: 2px solid #e5e7f5 !important;
    border-radius: 14px !important;
    padding: 14px 18px !important;
    font-size: 0.95em !important;
    background: #fafbff !important;
    transition: all 0.25s ease !important;
    box-shadow: 0 2px 8px rgba(0,0,0,0.02) !important;
}
#msg-input textarea:focus {
    border-color: #4f46e5 !important;
    box-shadow: 0 0 0 4px rgba(79, 70, 229, 0.1), 0 4px 12px rgba(79,70,229,0.08) !important;
    background: white !important;
    outline: none !important;
}

/* 自定义滚动条 */
#chatbot ::-webkit-scrollbar {
    width: 6px;
}
#chatbot ::-webkit-scrollbar-track {
    background: transparent;
}
#chatbot ::-webkit-scrollbar-thumb {
    background: #d1d5e8;
    border-radius: 3px;
}
#chatbot ::-webkit-scrollbar-thumb:hover {
    background: #a5b4fc;
}

/* 登录按钮 */
#sidebar button[variant="primary"] {
    background: linear-gradient(135deg, #4f46e5, #7c3aed) !important;
    border: none !important;
    border-radius: 10px !important;
    box-shadow: 0 4px 12px rgba(79, 70, 229, 0.2) !important;
}
"""

# ─── 意图标签 ───────────────────────────────────────────
INTENT_BADGES = {
    "knowledge": "📚 知识问答",
    "service": "🔧 业务操作",
    "escalation": "👤 转人工",
    "chitchat": "💬 闲聊",
}


# ─── API 函数 ───────────────────────────────────────────
def do_login(email: str, password: str):
    try:
        resp = httpx.post(
            f"{API_BASE}/api/auth/login",
            json={"email": email, "password": password},
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            _state["access_token"] = data["access_token"]
            _state["user_id"] = data.get("user_id", "")
            _state["role"] = data.get("role", "customer")
            _state["email"] = email
            _state["logged_in"] = True
            role_map = {"customer": "客户", "agent": "客服", "admin": "管理员"}
            role_cn = role_map.get(_state["role"], _state["role"])
            status_md = (
                f"### ✅ 已登录\n\n"
                f"**{email}**\n\n"
                f"角色：{role_cn} ｜ 状态：🟢 在线"
            )
            return status_md, gr.update(visible=True)
        else:
            detail = resp.json().get("detail", "未知错误")
            return f"### ❌ 登录失败\n\n{detail}", gr.update(visible=False)
    except Exception as e:
        return f"### ❌ 连接失败\n\n请确认后端已启动\n\n`{e}`", gr.update(visible=False)


def do_logout():
    _state.update({"access_token": "", "user_id": "", "role": "", "email": "", "logged_in": False})
    welcome = [{"role": "assistant", "content": "👋 你好！我是智云科技智能客服。\n\n请先在左侧登录，然后开始对话吧！"}]
    return "### 🔒 未登录\n\n请输入账号密码登录", gr.update(visible=False), welcome


def send_message(message: str, history: list):
    if not message.strip():
        return history, ""
    if not _state["logged_in"]:
        history = history + [
            {"role": "user", "content": message},
            {"role": "assistant", "content": "⚠️ 请先在左侧面板登录后再对话"},
        ]
        return history, ""

    history = history + [{"role": "user", "content": message}]
    try:
        headers = {"Authorization": f"Bearer {_state['access_token']}"}
        resp = httpx.post(
            f"{API_BASE}/api/chat/send",
            json={"message": message},
            headers=headers,
            timeout=200,
        )
        if resp.status_code == 200:
            data = resp.json()
            badge = INTENT_BADGES.get(data.get("intent", ""), "🤖")
            answer = data["answer"]
            formatted = f"{answer}\n\n*{badge}*"
            history = history + [{"role": "assistant", "content": formatted}]
        elif resp.status_code == 401:
            history = history + [{"role": "assistant", "content": "⚠️ Token 已过期，请重新登录"}]
        else:
            history = history + [{"role": "assistant", "content": f"❌ 请求失败 ({resp.status_code})"}]
    except Exception as e:
        history = history + [{"role": "assistant", "content": f"❌ 连接超时\n\n`{e}`"}]
    return history, ""


def quick_send(text, history):
    return send_message(text, history)


# ─── 构建界面 ───────────────────────────────────────────
with gr.Blocks(title="智云科技 - 智能客服") as demo:

    # 品牌头部
    gr.HTML(
        '<div id="brand-header">'
        '<h1>☁️ 智云科技 · 智能客服</h1>'
        '</div>'
    )

    with gr.Row(equal_height=True):
        # ─── 左侧边栏 ───
        with gr.Column(scale=1, min_width=260, elem_id="sidebar"):
            status_display = gr.Markdown("### 🔒 未登录\n\n请输入账号密码登录")

            with gr.Accordion("账号登录", open=True):
                email_input = gr.Textbox(label="邮箱", value="demo@test.com")
                pwd_input = gr.Textbox(label="密码", type="password", value="test123456")
                with gr.Row():
                    login_btn = gr.Button("🔑 登录", variant="primary", scale=2)
                    logout_btn = gr.Button("退出", scale=1)

            gr.Markdown("---")
            gr.Markdown("##### ⚡ 快捷操作")

            quick_area = gr.Column(visible=False)
            with quick_area:
                with gr.Row():
                    q1 = gr.Button("📚 退款政策", size="sm", elem_classes="quick-btn")
                    q2 = gr.Button("📦 查订单", size="sm", elem_classes="quick-btn")
                with gr.Row():
                    q3 = gr.Button("📋 建工单", size="sm", elem_classes="quick-btn")
                    q4 = gr.Button("👤 转人工", size="sm", elem_classes="quick-btn")

            gr.Markdown("---")
            gr.Markdown(
                "<center><small>v1.0 ｜ FastAPI + LangGraph + pgvector<br>"
                "BGE-M3 ｜ Redis ｜ Langfuse</small></center>"
            )

        # ─── 右侧聊天区 ───
        with gr.Column(scale=3, elem_id="chat-panel"):
            chatbot = gr.Chatbot(
                value=[{"role": "assistant", "content": "👋 你好！我是智云科技智能客服。\n\n我可以帮你：\n- 📚 解答产品/政策问题\n- 🔧 查订单、建工单、算退款\n- 👤 转接人工客服\n\n请先在左侧登录，然后开始对话吧！"}],
                height=500,
                show_label=False,
                elem_id="chatbot",
            )
            with gr.Row():
                msg_input = gr.Textbox(
                    placeholder="输入你的问题，按 Enter 发送...",
                    show_label=False,
                    scale=5,
                    container=False,
                    elem_id="msg-input",
                )
                send_btn = gr.Button("发送 ➤", variant="primary", scale=1, elem_id="send-btn")

    # ─── 事件绑定 ───────────────────────────────────────
    login_btn.click(do_login, inputs=[email_input, pwd_input], outputs=[status_display, quick_area])
    logout_btn.click(do_logout, inputs=[], outputs=[status_display, quick_area, chatbot])

    send_btn.click(send_message, inputs=[msg_input, chatbot], outputs=[chatbot, msg_input])
    msg_input.submit(send_message, inputs=[msg_input, chatbot], outputs=[chatbot, msg_input])

    # 快捷按钮 - 用 lambda 默认参数捕获文本
    q1.click(lambda h: quick_send("退款政策是什么？", h), inputs=[chatbot], outputs=[chatbot, msg_input])
    q2.click(lambda h: quick_send("帮我查一下订单状态", h), inputs=[chatbot], outputs=[chatbot, msg_input])
    q3.click(lambda h: quick_send("帮我创建一个工单", h), inputs=[chatbot], outputs=[chatbot, msg_input])
    q4.click(lambda h: quick_send("转人工客服", h), inputs=[chatbot], outputs=[chatbot, msg_input])


if __name__ == "__main__":
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        theme=gr.themes.Soft(),
        css=CUSTOM_CSS,
    )