#!/usr/bin/env python3
"""Index the three fictional SQLDEMO1 customers into local OpenSearch."""
import argparse
import base64
import csv
import getpass
import hmac
import http.client
import json
import ssl
from pathlib import Path

INDEX = "db2-customer-demo"
EXPECTED = {1: "Ananya Rao", 2: "Arjun Patel", 3: "Meera Shah"}


def read_demo(path):
    with path.open(encoding="utf-8", newline="") as source:
        rows = {}
        for raw_id, name in csv.reader(source, skipinitialspace=True):
            customer_id = int(raw_id)
            if customer_id in rows:
                raise ValueError("Duplicate customer ID in Db2 export")
            rows[customer_id] = name
    if rows != EXPECTED:
        raise ValueError("Expected only the three fictional SQLDEMO1 rows; refusing to import")
    return rows


def request(cert, tls, password, method, path, payload=None, content_type="application/json"):
    # The bundled lab certificate does not necessarily identify localhost.
    # Pin the certificate before sending credentials, and bind only to loopback.
    conn = http.client.HTTPSConnection(
        "127.0.0.1", 9200, timeout=15, context=tls
    )
    try:
        conn.connect()
        if not hmac.compare_digest(conn.sock.getpeercert(binary_form=True), cert):
            raise RuntimeError("OpenSearch certificate does not match the explicit local pin")
        token = base64.b64encode(f"admin:{password}".encode()).decode("ascii")
        if isinstance(payload, (dict, list)):
            payload = json.dumps(payload).encode()
        conn.request(method, path, body=payload, headers={
            "Authorization": "Basic " + token,
            "Content-Type": content_type,
            "Accept": "application/json",
        })
        response = conn.getresponse()
        body = response.read(1_000_000)
        return response.status, json.loads(body) if body else {}
    finally:
        conn.close()


def run(cert, tls, password, rows):
    status, result = request(cert, tls, password, "PUT", f"/{INDEX}", {
        "settings": {"number_of_shards": 1, "number_of_replicas": 0},
        "mappings": {"properties": {
            "customer_id": {"type": "integer"},
            "customer_name": {"type": "text"},
        }},
    })
    if not (status in {200, 201} or (
        status == 400 and result.get("error", {}).get("type") == "resource_already_exists_exception"
    )):
        raise RuntimeError(f"Index setup failed (HTTP {status})")
    lines = []
    for customer_id, name in rows.items():
        lines.append(json.dumps({"index": {"_id": str(customer_id)}}))
        lines.append(json.dumps({"customer_id": customer_id, "customer_name": name}))
    status, result = request(cert, tls, password, "POST", f"/{INDEX}/_bulk?refresh=wait_for",
                             ("\n".join(lines) + "\n").encode(), "application/x-ndjson")
    if status != 200 or result.get("errors") is not False or len(result.get("items", [])) != len(rows):
        raise RuntimeError(f"OpenSearch indexing failed (HTTP {status})")
    status, result = request(cert, tls, password, "POST", f"/{INDEX}/_search", {
        "query": {"match": {"customer_name": "Ananya"}}
    })
    if status != 200:
        raise RuntimeError(f"OpenSearch query failed (HTTP {status})")
    hits = [x["_source"] for x in result["hits"]["hits"]]
    if hits != [{"customer_id": 1, "customer_name": "Ananya Rao"}]:
        raise RuntimeError("Unexpected OpenSearch result")
    status, counts = request(cert, tls, password, "GET", f"/{INDEX}/_count")
    if status != 200 or counts.get("count") != len(rows):
        raise RuntimeError("OpenSearch document count did not match the Db2 export")
    print(f"Verified {len(rows)} documents; Ananya matched customer 1: Ananya Rao.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db2_export", type=Path)
    parser.add_argument("node_certificate", type=Path, help="Trusted local OpenSearch HTTP leaf certificate")
    parser.add_argument("ca_certificate", type=Path, help="Trusted local OpenSearch CA certificate")
    args = parser.parse_args()
    rows = read_demo(args.db2_export)
    cert = ssl.PEM_cert_to_DER_cert(args.node_certificate.read_text(encoding="ascii"))
    password = getpass.getpass("OpenSearch admin password: ")
    tls = ssl.create_default_context(cafile=str(args.ca_certificate))
    tls.check_hostname = False  # Exact server leaf is checked before sending auth.
    run(cert, tls, password, rows)


if __name__ == "__main__":
    main()
