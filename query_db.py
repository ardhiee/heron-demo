#!/usr/bin/env python3
"""
query_db.py

Utility script to query the persistent ChromaDB collections for Heron Plant B East.

Usage examples:
    python query_db.py "HVAC cooling failure and paper register drift"
    python query_db.py --collection kedb "compressor trip"
    python query_db.py --collection equipment_inventory "OPC-UA web press"
    python query_db.py --collection cascade_scenarios "server room overheating"
    python query_db.py --priority P1 "chiller capacity"
    python query_db.py --automation HITL "air pressure"
"""

import argparse
from pathlib import Path
import chromadb

WORKSPACE_DIR = Path(__file__).parent.resolve()
DB_DIR = WORKSPACE_DIR / "chroma_db"


def query_vector_db(
    query_text: str,
    collection_name: str = "all_knowledge",
    n_results: int = 3,
    where: dict = None
):
    client = chromadb.PersistentClient(path=str(DB_DIR))
    try:
        col = client.get_collection(name=collection_name)
    except Exception as e:
        print(f"Error: Collection '{collection_name}' not found. Available collections:")
        for c in client.list_collections():
            print(f" - {c.name}")
        return

    kwargs = {
        "query_texts": [query_text],
        "n_results": n_results
    }
    if where:
        kwargs["where"] = where

    results = col.query(**kwargs)
    
    print(f"\n==================================================")
    print(f"Query: '{query_text}'")
    print(f"Collection: '{collection_name}' | Max Results: {n_results}")
    if where:
        print(f"Filter: {where}")
    print(f"==================================================\n")

    ids = results["ids"][0] if results["ids"] else []
    docs = results["documents"][0] if results["documents"] else []
    metas = results["metadatas"][0] if results["metadatas"] else []
    distances = results["distances"][0] if "distances" in results and results["distances"] else []

    if not ids:
        print("No matching results found.")
        return

    for i, (doc_id, doc, meta) in enumerate(zip(ids, docs, metas), start=1):
        dist_str = f" (Distance: {distances[i-1]:.4f})" if distances else ""
        print(f"--- [Match #{i}] ID: {doc_id}{dist_str} ---")
        print(f"Metadata: {meta}")
        print("\nDocument Content:")
        print(doc)
        print("-" * 50 + "\n")


def main():
    parser = argparse.ArgumentParser(description="Query Heron Plant B East ChromaDB")
    parser.add_argument("query", type=str, help="Search query text")
    parser.add_argument(
        "--collection", "-c",
        type=str,
        default="all_knowledge",
        choices=["all_knowledge", "kedb", "equipment_inventory", "cascade_scenarios"],
        help="Collection to query (default: all_knowledge)"
    )
    parser.add_argument("--limit", "-n", type=int, default=3, help="Number of results (default: 3)")
    parser.add_argument("--priority", "-p", type=str, choices=["P1", "P2", "P3"], help="Filter by priority (KEDB)")
    parser.add_argument("--automation", "-a", type=str, choices=["AUTONOMOUS", "HITL"], help="Filter by automation level (KEDB)")
    parser.add_argument("--risk", "-r", type=str, choices=["CRITICAL", "HIGH", "MEDIUM", "LOW"], help="Filter by cascade risk (Equipment)")

    args = parser.parse_args()

    where_filter = {}
    if args.priority:
        where_filter["priority"] = args.priority
    if args.automation:
        where_filter["automation_level"] = args.automation
    if args.risk:
        where_filter["cascade_risk"] = args.risk

    query_vector_db(
        query_text=args.query,
        collection_name=args.collection,
        n_results=args.limit,
        where=where_filter if where_filter else None
    )


if __name__ == "__main__":
    main()
