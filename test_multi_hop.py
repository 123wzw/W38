import asyncio
from nl2cypher import nl2cypher


async def test_multi_hop_parser():
    test_cases = [
        "爱因斯坦的学生有哪些？",
        "爱因斯坦的学生的导师是谁？",
        "爱因斯坦的学生的朋友有哪些？",
        "爱因斯坦的朋友的著作有哪些？",
        "爱因斯坦的学生的工作单位是什么？",
        "爱因斯坦的学生的导师的朋友是谁？",
        "牛顿的著作有哪些？",
        "霍金的工作单位有哪些？",
    ]

    print("=" * 80)
    print("测试多跳关系解析器")
    print("=" * 80)

    for question in test_cases:
        print(f"\n问题: {question}")
        print("-" * 80)

        parsed = nl2cypher.parse_hop_chain(question)
        if parsed:
            start_entity, relation_chain = parsed
            print(f"起始实体: {start_entity}")
            print(f"关系链: {len(relation_chain)} 跳")
            for i, rel in enumerate(relation_chain):
                print(f"  第{i+1}跳: {rel['rel']} ({rel['direction']}) -> {rel['target_label']}")

        cypher = nl2cypher.multi_hop_match(question)
        if cypher:
            print(f"\n生成的 Cypher:")
            print(f"  {cypher}")
        else:
            print("无法解析（将使用模板或LLM）")

        print("-" * 80)

    print("\n" + "=" * 80)
    print("测试 convert 方法（完整流程）")
    print("=" * 80)

    for question in test_cases:
        print(f"\n问题: {question}")
        cypher, method = await nl2cypher.convert(question)
        if cypher:
            print(f"转换方法: {method}")
            print(f"Cypher: {cypher}")
        else:
            print("转换失败")


if __name__ == "__main__":
    asyncio.run(test_multi_hop_parser())
