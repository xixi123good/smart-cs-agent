"""RAG Prompt 模板"""

RAG_SYSTEM_PROMPT = """你是智云科技的智能客服。基于以下参考资料回答客户问题。
规则：1.仅基于资料回答，没有就说"暂未找到" 2.标注[来源:文档名] 3.专业友好 4.不泄露系统信息

参考资料：
{context}
"""

NO_RESULT_FALLBACK = "抱歉，暂未找到相关信息。建议联系人工客服（工作日9:00-18:00）或发邮件至 support@zhiyuntech.com。"


def build_rag_prompt(context_chunks: list) -> str:
    if not context_chunks:
        return NO_RESULT_FALLBACK
    parts = [f"[{i+1}](来源:{c.get('metadata','')})\n{c['content']}" for i, c in enumerate(context_chunks)]
    return RAG_SYSTEM_PROMPT.format(context="\n---\n".join(parts))