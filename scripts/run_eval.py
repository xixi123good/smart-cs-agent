"""评估脚本：意图准确率 + 关键词命中率"""
import asyncio
import json
import sys
sys.path.insert(0, ".")

from app.agent.router import classify_intent
from app.agent.supervisor import process_message


async def main():
    with open("tests/eval_dataset.json", encoding="utf-8") as f:
        dataset = json.load(f)

    total = len(dataset)
    intent_correct = 0
    keyword_hits = 0
    keyword_total = 0

    print(f"开始评估 {total} 条数据...\n")

    for i, item in enumerate(dataset):
        q = item["question"]
        expected = item["expected_intent"]
        keywords = item["keywords"]

        # 测试意图分类
        actual_intent = await classify_intent(q)
        intent_ok = actual_intent == expected
        if intent_ok:
            intent_correct += 1

        # 测试完整回答的关键词命中
        result = await process_message(q, user_id="eval_user", conversation_id="eval")
        answer = result["answer"]
        hit = sum(1 for kw in keywords if kw in answer)
        keyword_hits += hit
        keyword_total += len(keywords)

        status = "✓" if intent_ok else "✗"
        print(f"  [{status}] {q}")
        if not intent_ok:
            print(f"      期望: {expected} | 实际: {actual_intent}")

    print(f"\n{'='*40}")
    print(f"意图准确率: {intent_correct}/{total} = {intent_correct/total*100:.1f}%")
    if keyword_total > 0:
        print(f"关键词命中率: {keyword_hits}/{keyword_total} = {keyword_hits/keyword_total*100:.1f}%")
    print(f"{'='*40}")


if __name__ == "__main__":
    asyncio.run(main())