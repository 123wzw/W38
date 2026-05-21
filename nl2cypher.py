import re
import httpx
from typing import Optional, Tuple, List, Dict
from config import settings


class NL2Cypher:
    def __init__(self):
        self.relation_map = {
            "学生": {"rel": "TEACHES", "direction": "in", "target_label": "Person"},
            "老师": {"rel": "TEACHES", "direction": "out", "target_label": "Person"},
            "导师": {"rel": "TEACHES", "direction": "out", "target_label": "Person"},
            "教师": {"rel": "TEACHES", "direction": "out", "target_label": "Person"},
            "教授": {"rel": "TEACHES", "direction": "out", "target_label": "Person"},
            "朋友": {"rel": "FRIEND", "direction": "out", "target_label": "Person"},
            "好友": {"rel": "FRIEND", "direction": "out", "target_label": "Person"},
            "同事": {"rel": "COLLEAGUE", "direction": "out", "target_label": "Person"},
            "出生地": {"rel": "BORN_IN", "direction": "out", "target_label": "City"},
            "出生城市": {"rel": "BORN_IN", "direction": "out", "target_label": "City"},
            "国籍": {"rel": "HAS_NATIONALITY", "direction": "out", "target_label": "Country"},
            "国家": {"rel": "HAS_NATIONALITY", "direction": "out", "target_label": "Country"},
            "奖项": {"rel": "WON", "direction": "out", "target_label": "Award"},
            "荣誉": {"rel": "WON", "direction": "out", "target_label": "Award"},
            "著作": {"rel": "WROTE", "direction": "out", "target_label": "Book"},
            "作品": {"rel": "WROTE", "direction": "out", "target_label": "Book"},
            "书": {"rel": "WROTE", "direction": "out", "target_label": "Book"},
            "书籍": {"rel": "WROTE", "direction": "out", "target_label": "Book"},
            "工作单位": {"rel": "WORKS_AT", "direction": "out", "target_label": "Organization"},
            "就职单位": {"rel": "WORKS_AT", "direction": "out", "target_label": "Organization"},
            "公司": {"rel": "WORKS_AT", "direction": "out", "target_label": "Organization"},
            "学校": {"rel": "WORKS_AT", "direction": "out", "target_label": "Organization"},
            "机构": {"rel": "WORKS_AT", "direction": "out", "target_label": "Organization"},
        }

        self.templates = [
            {
                "patterns": [
                    r"(?P<person>.+?)的学生有哪些",
                    r"(?P<person>.+?)有哪些学生",
                    r"谁是(?P<person>.+?)的学生"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}})-[:TEACHES]->(s:Person) RETURN s.name AS student_name"
            },
            {
                "patterns": [
                    r"(?P<person>.+?)的老师是谁",
                    r"(?P<person>.+?)的老师有哪些",
                    r"谁教(?P<person>.+?)"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}})<-[:TEACHES]-(t:Person) RETURN t.name AS teacher_name"
            },
            {
                "patterns": [
                    r"(?P<person>.+?)出生于哪里",
                    r"(?P<person>.+?)的出生地是哪里",
                    r"(?P<person>.+?)在哪里出生"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}})-[:BORN_IN]->(c:City) RETURN c.name AS birth_place"
            },
            {
                "patterns": [
                    r"(?P<person>.+?)的出生日期",
                    r"(?P<person>.+?)出生于哪一年",
                    r"(?P<person>.+?)什么时候出生"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}}) RETURN p.birth_year AS birth_year"
            },
            {
                "patterns": [
                    r"(?P<person>.+?)的国籍是什么",
                    r"(?P<person>.+?)是哪国人"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}})-[:HAS_NATIONALITY]->(c:Country) RETURN c.name AS nationality"
            },
            {
                "patterns": [
                    r"(?P<person>.+?)获得过什么奖项",
                    r"(?P<person>.+?)的奖项有哪些",
                    r"(?P<person>.+?)获得过哪些荣誉"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}})-[:WON]->(a:Award) RETURN a.name AS award_name, a.year AS award_year"
            },
            {
                "patterns": [
                    r"(?P<person>.+?)的著作有哪些",
                    r"(?P<person>.+?)写过什么书",
                    r"(?P<person>.+?)的作品"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}})-[:WROTE]->(b:Book) RETURN b.title AS book_title, b.year AS publish_year"
            },
            {
                "patterns": [
                    r"(?P<person>.+?)的朋友有哪些",
                    r"谁是(?P<person>.+?)的朋友",
                    r"(?P<person>.+?)认识谁"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}})-[:FRIEND]->(f:Person) RETURN f.name AS friend_name"
            },
            {
                "patterns": [
                    r"(?P<person>.+?)在哪工作",
                    r"(?P<person>.+?)的工作单位",
                    r"(?P<person>.+?)就职于哪里"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}})-[:WORKS_AT]->(o:Organization) RETURN o.name AS organization_name"
            },
            {
                "patterns": [
                    r"介绍一下(?P<person>.+?)",
                    r"(?P<person>.+?)是谁",
                    r"关于(?P<person>.+?)的信息"
                ],
                "cypher": "MATCH (p:Person {{name: '{person}'}}) RETURN p.name AS name, p.birth_year AS birth_year, p.description AS description"
            }
        ]

    def template_match(self, question: str) -> Optional[str]:
        for template in self.templates:
            for pattern in template["patterns"]:
                match = re.search(pattern, question)
                if match:
                    params = match.groupdict()
                    return template["cypher"].format(**params)
        return None

    def parse_hop_chain(self, question: str) -> Optional[Tuple[str, List[Dict]]]:
        clean_q = question.strip()
        clean_q = re.sub(r'[？?！!。.]$', '', clean_q)
        clean_q = re.sub(r'^(谁是|什么是|介绍一下|有哪些|是谁|是什么)', '', clean_q)
        clean_q = re.sub(r'(有哪些|是谁|是什么|有谁)$', '', clean_q)
        clean_q = clean_q.strip()

        if '的' not in clean_q:
            return None

        parts = clean_q.split('的')
        if len(parts) < 2:
            return None

        start_entity = parts[0].strip()
        if not start_entity:
            return None

        relation_chain = []
        for i in range(1, len(parts)):
            rel_text = parts[i].strip()
            if not rel_text:
                continue

            matched = None
            for rel_key in sorted(self.relation_map.keys(), key=len, reverse=True):
                if rel_key in rel_text:
                    matched = self.relation_map[rel_key]
                    break

            if matched:
                relation_chain.append(matched)
            else:
                return None

        if len(relation_chain) >= 1:
            return start_entity, relation_chain
        return None

    def build_hop_cypher(self, start_entity: str, relation_chain: List[Dict]) -> str:
        var_names = ['n' + str(i) for i in range(len(relation_chain) + 1)]
        labels = ['Person'] + [r['target_label'] for r in relation_chain]

        path_parts = [f"({var_names[0]}:{labels[0]})"]
        for i, rel in enumerate(relation_chain):
            to_var = var_names[i + 1]
            to_label = labels[i + 1]
            if rel['direction'] == 'out':
                path_parts.append(f"-[:{rel['rel']}]->({to_var}:{to_label})")
            else:
                path_parts.append(f"<-[:{rel['rel']}]-({to_var}:{to_label})")

        match_clause = "MATCH " + "".join(path_parts)
        where_clause = f"WHERE {var_names[0]}.name = '{start_entity}'"

        last_var = var_names[-1]
        last_label = labels[-1]

        if last_label == 'Person':
            return_clause = f"RETURN DISTINCT {last_var}.name AS result_name"
        elif last_label == 'City':
            return_clause = f"RETURN DISTINCT {last_var}.name AS city_name"
        elif last_label == 'Country':
            return_clause = f"RETURN DISTINCT {last_var}.name AS country_name"
        elif last_label == 'Award':
            return_clause = f"RETURN DISTINCT {last_var}.name AS award_name, {last_var}.year AS award_year"
        elif last_label == 'Book':
            return_clause = f"RETURN DISTINCT {last_var}.title AS book_title, {last_var}.year AS publish_year"
        elif last_label == 'Organization':
            return_clause = f"RETURN DISTINCT {last_var}.name AS organization_name"
        else:
            return_clause = f"RETURN DISTINCT {last_var}.name AS result_name"

        return f"{match_clause} {where_clause} {return_clause}"

    def build_subgraph_cypher(self, base_cypher: str) -> Optional[str]:
        path_match = re.search(r'MATCH\s+(.+?)\s+WHERE', base_cypher, re.IGNORECASE | re.DOTALL)
        if not path_match:
            path_match = re.search(r'MATCH\s+(.+?)\s+RETURN', base_cypher, re.IGNORECASE | re.DOTALL)

        if path_match:
            path_pattern = path_match.group(1).strip()
            return f"MATCH path={path_pattern} RETURN path"

        return None

    def multi_hop_match(self, question: str) -> Optional[str]:
        parsed = self.parse_hop_chain(question)
        if not parsed:
            return None
        start_entity, relation_chain = parsed
        return self.build_hop_cypher(start_entity, relation_chain)

    async def llm_generate(self, question: str) -> Optional[str]:
        if not settings.LLM_API_KEY:
            return None

        prompt = f"""你是一个 Cypher 查询生成专家。请将以下自然语言问题转换为 Neo4j Cypher 查询语句。

图数据库结构:
- 节点标签: Person, City, Country, Award, Book, Organization
- 关系类型: TEACHES, BORN_IN, HAS_NATIONALITY, WON, WROTE, FRIEND, WORKS_AT

问题: {question}

请只返回 Cypher 查询语句，不要包含任何其他内容。"""

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    settings.LLM_API_URL,
                    headers={
                        "Authorization": f"Bearer {settings.LLM_API_KEY}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": settings.LLM_MODEL,
                        "messages": [{"role": "user", "content": prompt}],
                        "temperature": 0
                    }
                )
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"].strip()
        except Exception as e:
            print(f"LLM API 调用失败: {e}")
            return None

    async def convert(self, question: str) -> Tuple[Optional[str], str]:
        cypher = self.multi_hop_match(question)
        if cypher:
            return cypher, "multi_hop"

        cypher = self.template_match(question)
        if cypher:
            return cypher, "template"

        cypher = await self.llm_generate(question)
        if cypher:
            return cypher, "llm"

        return None, "none"


nl2cypher = NL2Cypher()
