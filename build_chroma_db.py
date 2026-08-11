#!/usr/bin/env python3
"""
build_chroma_db.py

Ingests CSV reference data for Heron Print & Packaging (Plant B East) into persistent ChromaDB collections:
1. 'kedb': Known Error Database (12 entries covering failure modes, root causes, workarounds, HITL/AUTONOMOUS).
2. 'equipment_inventory': Equipment Inventory (assets, key sensors, KPIs, failure modes, cascade risks).
3. 'cascade_scenarios': Cascade Scenarios (multi-step cross-domain propagation paths).
4. 'all_knowledge': Unified collection containing all entries for comprehensive cross-collection retrieval.
"""

import csv
import os
import shutil
import sys
from pathlib import Path
import chromadb

WORKSPACE_DIR = Path(__file__).parent.resolve()
DB_DIR = WORKSPACE_DIR / "chroma_db"

KEDB_CSV = WORKSPACE_DIR / "heron-kedb - KEDB.csv"
EQUIPMENT_CSV = WORKSPACE_DIR / "heron-kedb - Equipment Inventory.csv"
CASCADE_CSV = WORKSPACE_DIR / "heron-kedb - Cascade Scenarios.csv"
LEGEND_CSV = WORKSPACE_DIR / "heron-kedb - Legend.csv"


def clean_text(val: str) -> str:
    if val is None:
        return ""
    return str(val).strip()


def ingest_kedb(client: chromadb.ClientAPI):
    print("Ingesting KEDB entries...")
    col = client.get_or_create_collection(
        name="kedb",
        metadata={"description": "Heron Plant B East Known Error Database (KEDB)"}
    )
    
    ids = []
    documents = []
    metadatas = []

    with open(KEDB_CSV, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            kedb_id = clean_text(row.get("KEDB ID"))
            if not kedb_id:
                continue
            
            category = clean_text(row.get("Category"))
            equipment = clean_text(row.get("Equipment Affected"))
            fault_name = clean_text(row.get("Fault Name"))
            fault_sig = clean_text(row.get("Fault Signature (Sensor Pattern)"))
            root_cause = clean_text(row.get("Root Cause"))
            workaround = clean_text(row.get("Temporary Workaround"))
            resolution = clean_text(row.get("Permanent Resolution Steps"))
            automation = clean_text(row.get("Automation Level"))
            approver = clean_text(row.get("Approver (if HITL)"))
            priority = clean_text(row.get("Priority"))
            est_time = clean_text(row.get("Est. Resolution Time"))
            recurrence = clean_text(row.get("Recurrence Pattern"))
            notes = clean_text(row.get("Notes"))

            doc_text = f"""[KEDB ID: {kedb_id}] {fault_name}
Category: {category}
Equipment Affected: {equipment}
Priority: {priority} | Automation Level: {automation} | Approver: {approver} | Est. Resolution Time: {est_time}

Fault Signature (Sensor Pattern):
{fault_sig}

Root Cause:
{root_cause}

Temporary Workaround:
{workaround}

Permanent Resolution Steps:
{resolution}

Recurrence Pattern:
{recurrence}

Notes:
{notes}"""

            metadata = {
                "doc_type": "kedb",
                "kedb_id": kedb_id,
                "category": category,
                "fault_name": fault_name,
                "equipment_affected": equipment,
                "automation_level": automation,
                "approver": approver,
                "priority": priority,
                "est_resolution_time": est_time,
                "source": "heron-kedb - KEDB.csv"
            }

            ids.append(kedb_id)
            documents.append(doc_text)
            metadatas.append(metadata)

    col.upsert(ids=ids, documents=documents, metadatas=metadatas)
    print(f"✓ Successfully ingested {len(ids)} KEDB entries into 'kedb' collection.")
    return ids, documents, metadatas


def ingest_equipment(client: chromadb.ClientAPI):
    print("Ingesting Equipment Inventory...")
    col = client.get_or_create_collection(
        name="equipment_inventory",
        metadata={"description": "Heron Plant B East Equipment & Asset Inventory"}
    )
    
    ids = []
    documents = []
    metadatas = []

    with open(EQUIPMENT_CSV, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            eq_id = clean_text(row.get("Equipment ID"))
            if not eq_id:
                continue
            
            zone = clean_text(row.get("Zone"))
            eq_name = clean_text(row.get("Equipment Name"))
            eq_type = clean_text(row.get("Type"))
            description = clean_text(row.get("Description"))
            sensors = clean_text(row.get("Key Sensors & Parameters"))
            kpis = clean_text(row.get("KPIs to Monitor"))
            warnings = clean_text(row.get("Warning Signs (Trending Fault Indicators)"))
            failure_modes = clean_text(row.get("Typical Failure Modes"))
            cascade_risk = clean_text(row.get("Cascade Risk"))
            protocol = clean_text(row.get("Protocol / Interface"))

            doc_text = f"""[Equipment ID: {eq_id}] {eq_name}
Zone: {zone} | Type: {eq_type} | Protocol/Interface: {protocol}
Cascade Risk: {cascade_risk}

Description:
{description}

Key Sensors & Parameters:
{sensors}

KPIs to Monitor:
{kpis}

Warning Signs / Trending Fault Indicators:
{warnings}

Typical Failure Modes:
{failure_modes}"""

            metadata = {
                "doc_type": "equipment",
                "equipment_id": eq_id,
                "equipment_name": eq_name,
                "zone": zone,
                "type": eq_type,
                "cascade_risk": cascade_risk,
                "protocol": protocol,
                "source": "heron-kedb - Equipment Inventory.csv"
            }

            ids.append(f"EQ-{eq_id}")
            documents.append(doc_text)
            metadatas.append(metadata)

    col.upsert(ids=ids, documents=documents, metadatas=metadatas)
    print(f"✓ Successfully ingested {len(ids)} equipment records into 'equipment_inventory' collection.")
    return ids, documents, metadatas


def ingest_cascade_scenarios(client: chromadb.ClientAPI):
    print("Ingesting Cascade Scenarios...")
    col = client.get_or_create_collection(
        name="cascade_scenarios",
        metadata={"description": "Heron Plant B East Multi-step Cross-Domain Cascade Scenarios"}
    )
    
    ids = []
    documents = []
    metadatas = []

    with open(CASCADE_CSV, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for idx, row in enumerate(reader, start=1):
            scenario_id = clean_text(row.get("Scenario ID"))
            if not scenario_id:
                continue
            
            scenario_name = clean_text(row.get("Scenario Name")).strip('"')
            step = clean_text(row.get("Step"))
            domain = clean_text(row.get("Domain"))
            event = clean_text(row.get("Event / Alarm"))
            equipment = clean_text(row.get("Equipment / Asset"))
            sensor = clean_text(row.get("Sensor / Signal"))
            consequence = clean_text(row.get("Consequence"))
            team = clean_text(row.get("Team Notified"))

            step_int = int(step) if step.isdigit() else idx

            doc_text = f"""[Cascade Scenario: {scenario_id} - Step {step}] {scenario_name}
Domain: {domain} | Equipment/Asset: {equipment} | Team Notified: {team}

Event / Alarm:
{event}

Sensor / Signal:
{sensor}

Consequence:
{consequence}"""

            metadata = {
                "doc_type": "cascade_scenario",
                "scenario_id": scenario_id,
                "scenario_name": scenario_name,
                "step": step_int,
                "domain": domain,
                "equipment": equipment,
                "team_notified": team,
                "source": "heron-kedb - Cascade Scenarios.csv"
            }

            ids.append(f"{scenario_id}-step-{step}")
            documents.append(doc_text)
            metadatas.append(metadata)

    col.upsert(ids=ids, documents=documents, metadatas=metadatas)
    print(f"✓ Successfully ingested {len(ids)} cascade scenario steps into 'cascade_scenarios' collection.")
    return ids, documents, metadatas


def ingest_all_knowledge(client: chromadb.ClientAPI, all_records: list):
    print("Ingesting into unified 'all_knowledge' collection...")
    col = client.get_or_create_collection(
        name="all_knowledge",
        metadata={"description": "Unified knowledge base across KEDB, Equipment Inventory, and Cascade Scenarios"}
    )
    
    all_ids = []
    all_docs = []
    all_metas = []

    for ids, docs, metas in all_records:
        all_ids.extend(ids)
        all_docs.extend(docs)
        all_metas.extend(metas)

    col.upsert(ids=all_ids, documents=all_docs, metadatas=all_metas)
    print(f"✓ Successfully ingested {len(all_ids)} total records into 'all_knowledge' collection.")


def main():
    print("==================================================")
    print("Building Heron Plant B East ChromaDB Vector Database")
    print(f"Database Directory: {DB_DIR}")
    print("==================================================")

    client = chromadb.PersistentClient(path=str(DB_DIR))

    kedb_records = ingest_kedb(client)
    equipment_records = ingest_equipment(client)
    cascade_records = ingest_cascade_scenarios(client)

    ingest_all_knowledge(client, [kedb_records, equipment_records, cascade_records])

    print("\n✓ ChromaDB build completed successfully!")
    print(f"Collections created:")
    for collection in client.list_collections():
        print(f" - {collection.name} (count: {collection.count()})")


if __name__ == "__main__":
    main()
