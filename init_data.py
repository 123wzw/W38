from database import db


def init_sample_data():
    print("开始初始化示例数据...")

    queries = [
        "MATCH (n) DETACH DELETE n",
        """
        CREATE (einstein:Person {name: '阿尔伯特·爱因斯坦', birth_year: 1879, description: '理论物理学家，相对论创立者'})
        CREATE (ulm:City {name: '乌尔姆'})
        CREATE (germany:Country {name: '德国'})
        CREATE (switzerland:Country {name: '瑞士'})
        CREATE (usa:Country {name: '美国'})
        CREATE (nobel:Award {name: '诺贝尔物理学奖', year: 1921})
        CREATE (relativity:Book {title: '广义相对论基础', year: 1916})
        CREATE (photoelectric:Book {title: '关于光的产生和转化的一个启发性观点', year: 1905})
        CREATE (princeton:Organization {name: '普林斯顿高等研究院'})
        CREATE (zurich:Organization {name: '苏黎世联邦理工学院'})
        
        CREATE (einstein)-[:BORN_IN]->(ulm)
        CREATE (einstein)-[:HAS_NATIONALITY]->(germany)
        CREATE (einstein)-[:HAS_NATIONALITY]->(switzerland)
        CREATE (einstein)-[:HAS_NATIONALITY]->(usa)
        CREATE (einstein)-[:WON]->(nobel)
        CREATE (einstein)-[:WROTE]->(relativity)
        CREATE (einstein)-[:WROTE]->(photoelectric)
        CREATE (einstein)-[:WORKS_AT]->(princeton)
        CREATE (einstein)-[:WORKS_AT]->(zurich)
        """,
        """
        CREATE (oppenheimer:Person {name: '罗伯特·奥本海默', birth_year: 1904, description: '理论物理学家，原子弹之父'})
        CREATE (feynman:Person {name: '理查德·费曼', birth_year: 1918, description: '理论物理学家，量子电动力学奠基人'})
        CREATE (schrodinger:Person {name: '埃尔温·薛定谔', birth_year: 1887, description: '理论物理学家，量子力学奠基人之一'})
        CREATE (bohr:Person {name: '尼尔斯·玻尔', birth_year: 1885, description: '理论物理学家，量子力学奠基人之一'})
        CREATE (curie:Person {name: '玛丽·居里', birth_year: 1867, description: '物理学家、化学家，放射性研究先驱'})
        
        CREATE (einstein)-[:TEACHES]->(oppenheimer)
        CREATE (einstein)-[:TEACHES]->(feynman)
        CREATE (einstein)-[:FRIEND]->(bohr)
        CREATE (einstein)-[:FRIEND]->(curie)
        CREATE (oppenheimer)-[:TEACHES]->(feynman)
        CREATE (bohr)-[:TEACHES]->(oppenheimer)
        """,
        """
        CREATE (newton:Person {name: '艾萨克·牛顿', birth_year: 1643, description: '物理学家、数学家，经典力学奠基人'})
        CREATE (principia:Book {title: '自然哲学的数学原理', year: 1687})
        CREATE (cambridge:Organization {name: '剑桥大学'})
        CREATE (england:Country {name: '英国'})
        CREATE (london:City {name: '伦敦'})
        
        CREATE (newton)-[:WROTE]->(principia)
        CREATE (newton)-[:WORKS_AT]->(cambridge)
        CREATE (newton)-[:HAS_NATIONALITY]->(england)
        CREATE (newton)-[:BORN_IN]->(london)
        """,
        """
        CREATE (hawking:Person {name: '史蒂芬·霍金', birth_year: 1942, description: '理论物理学家、宇宙学家'})
        CREATE (time:Book {title: '时间简史', year: 1988})
        CREATE (oxford:Organization {name: '牛津大学'})
        
        CREATE (hawking)-[:WROTE]->(time)
        CREATE (hawking)-[:WORKS_AT]->(cambridge)
        CREATE (hawking)-[:WORKS_AT]->(oxford)
        CREATE (hawking)-[:HAS_NATIONALITY]->(england)
        """
    ]

    for i, query in enumerate(queries):
        try:
            db.execute_write(query)
            print(f"执行查询 {i + 1}/{len(queries)} 成功")
        except Exception as e:
            print(f"执行查询 {i + 1}/{len(queries)} 失败: {e}")

    print("示例数据初始化完成！")
    print("\n你可以尝试以下问题：")
    print("1. 爱因斯坦的学生有哪些？")
    print("2. 爱因斯坦出生于哪里？")
    print("3. 爱因斯坦获得过什么奖项？")
    print("4. 爱因斯坦的著作有哪些？")
    print("5. 爱因斯坦的朋友有哪些？")
    print("6. 爱因斯坦在哪工作？")
    print("7. 介绍一下爱因斯坦")
    print("8. 费曼的老师是谁？")


if __name__ == "__main__":
    init_sample_data()
