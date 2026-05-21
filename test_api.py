import asyncio
import httpx


async def test_api():
    base_url = "http://localhost:8000"

    test_questions = [
        "爱因斯坦的学生有哪些？",
        "爱因斯坦出生于哪里？",
        "爱因斯坦获得过什么奖项？",
        "爱因斯坦的著作有哪些？",
        "爱因斯坦的朋友有哪些？",
        "爱因斯坦在哪工作？",
        "介绍一下爱因斯坦",
        "费曼的老师是谁？",
        "爱因斯坦的学生的导师是谁？",
        "爱因斯坦的学生的朋友有哪些？",
        "爱因斯坦的朋友的著作有哪些？",
        "爱因斯坦的学生的工作单位是什么？"
    ]

    print("=" * 60)
    print("测试 NL2Cypher API")
    print("=" * 60)

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(f"{base_url}/health")
            print(f"\n健康检查: {response.json()}")

            for question in test_questions:
                print(f"\n{'-' * 60}")
                print(f"问题: {question}")
                print("-" * 60)

                try:
                    response = await client.post(
                        f"{base_url}/ask",
                        json={"question": question}
                    )
                    result = response.json()

                    print(f"转换方法: {result.get('conversion_method')}")
                    print(f"Cypher: {result.get('cypher_query')}")
                    print(f"结果数: {result.get('result_count')}")
                    print("结果:")
                    for r in result.get('results', []):
                        print(f"  {r}")
                except Exception as e:
                    print(f"请求失败: {e}")

    except Exception as e:
        print(f"连接失败: {e}")
        print("请确保服务已启动: python main.py")


if __name__ == "__main__":
    asyncio.run(test_api())
