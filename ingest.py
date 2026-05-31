from qdrant_client import QdrantClient


def ingest_data():
    print("Connecting to local Qdrant...")
    client = QdrantClient(url="http://localhost:6333")

    print("Loading local embedding model...")
    client.set_model("BAAI/bge-small-en-v1.5")

    collection_name = "aiops_docs"

    if client.collection_exists(collection_name):
        client.delete_collection(collection_name)

    documents = [
        """
        GRAFANALIB TEMPLATE: Basic TimeSeries Dashboard
        When asked to create a basic dashboard, ALWAYS use this exact structure and import `Dashboard`, `TimeSeries`, and `Target` from `grafanalib.core`. 
        Do not use raw dictionaries.

```python
        from grafanalib.core import Dashboard, TimeSeries, Target

        dashboard = Dashboard(
            title="Service Dashboard",
            panels=[
                TimeSeries(
                    title="Metric Usage",
                    targets=[Target(expr="YOUR_PROMETHEUS_METRIC_HERE", refId="A")]
                )
            ]
        )
        ```
        """,
        """
        ARCHITECTURE DOC: Node Exporter Metrics
        We use Prometheus Node Exporter to monitor server hardware.
        - To monitor CPU usage, query the `node_cpu_seconds_total` metric.
        - To monitor Memory, query `node_memory_MemTotal_bytes` and `node_memory_MemFree_bytes`.
        """,
        """
        GRAFANALIB TEMPLATE: Multiple Panels
        To create a dashboard with multiple panels, add them to the `panels` list.

```python
        from grafanalib.core import Dashboard, TimeSeries, Target

        dashboard = Dashboard(
            title="Multi-Metric Dashboard",
            panels=[
                TimeSeries(
                    title="Panel 1",
                    targets=[Target(expr="metric_one", refId="A")],
                    gridPos={"h": 8, "w": 12, "x": 0, "y": 0}
                ),
                TimeSeries(
                    title="Panel 2",
                    targets=[Target(expr="metric_two", refId="A")],
                    gridPos={"h": 8, "w": 12, "x": 12, "y": 0}
                )
            ]
        )
        ```
        """,
    ]

    metadata = [
        {"type": "code_template", "topic": "grafanalib"},
        {"type": "architecture", "topic": "infrastructure"},
        {"type": "code_template", "topic": "grafanalib"},
    ]

    print(
        f"Embedding and inserting {len(documents)} documents into '{collection_name}'..."
    )

    client.add(
        collection_name=collection_name,
        documents=documents,
        metadata=metadata,
        ids=list(range(1, len(documents) + 1)),
    )

    print(
        "Ingestion complete! You can view your vectors at http://localhost:6333/dashboard"
    )


if __name__ == "__main__":
    ingest_data()
