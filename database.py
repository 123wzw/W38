from neo4j import GraphDatabase
from config import settings


class Neo4jDatabase:
    def __init__(self):
        self.driver = GraphDatabase.driver(
            settings.NEO4J_URI,
            auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
        )

    def close(self):
        self.driver.close()

    def execute_query(self, query: str, parameters: dict = None) -> list:
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return [dict(record) for record in result]

    def execute_write(self, query: str, parameters: dict = None) -> int:
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return result.consume().counters.nodes_created

    def get_subgraph(self, query: str, parameters: dict = None) -> dict:
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            nodes = {}
            edges = []
            edge_ids = set()

            for record in result:
                for key, value in record.items():
                    self._extract_graph_elements(value, nodes, edges, edge_ids)

            return {
                "nodes": list(nodes.values()),
                "edges": edges
            }

    def _extract_graph_elements(self, value, nodes, edges, edge_ids):
        if hasattr(value, 'labels'):
            node_id = str(value.id)
            if node_id not in nodes:
                labels = list(value.labels)
                props = dict(value)
                display_name = props.get('name') or props.get('title') or f"Node {node_id}"
                nodes[node_id] = {
                    "id": node_id,
                    "labels": labels,
                    "label": labels[0] if labels else "Node",
                    "name": display_name,
                    "properties": props
                }

        elif hasattr(value, 'start_node_id'):
            edge_id = str(value.id)
            if edge_id not in edge_ids:
                edge_ids.add(edge_id)
                start_id = str(value.start_node_id)
                end_id = str(value.end_node_id)
                edges.append({
                    "id": edge_id,
                    "source": start_id,
                    "target": end_id,
                    "relationship": value.type,
                    "properties": dict(value)
                })

        elif isinstance(value, list):
            for item in value:
                self._extract_graph_elements(item, nodes, edges, edge_ids)

        elif isinstance(value, dict):
            for item in value.values():
                self._extract_graph_elements(item, nodes, edges, edge_ids)


db = Neo4jDatabase()
