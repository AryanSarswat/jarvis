"""Smoke tests — verify all services are up and the pipeline works end-to-end."""

import sys

import httpx

BASE = "http://localhost"
SERVICES = {
    "gateway": 8000,
    "auth": 8001,
    "perception": 8002,
    "brain": 8003,
    "agents": 8004,
    "output_composer": 8005,
}


def test_health():
    """Check all services are healthy."""
    print("=== Health Checks ===")
    all_ok = True
    for name, port in SERVICES.items():
        try:
            resp = httpx.get(f"{BASE}:{port}/health", timeout=5)
            status = resp.json().get("status")
            ok = status == "ok"
            print(f"  {name:20s} → {'OK' if ok else 'FAIL'}")
            if not ok:
                all_ok = False
        except Exception as e:
            print(f"  {name:20s} → DOWN ({e})")
            all_ok = False
    return all_ok


def test_auth():
    """Test auth stub returns owner."""
    print("\n=== Auth ===")
    resp = httpx.post(
        f"{BASE}:8001/verify",
        json={
            "request_id": "test1",
            "source": {"node_id": "test", "type": "repl"},
            "timestamp": "2024-01-01T00:00:00",
            "payload": {"text": "hello"},
        },
        timeout=5,
    )
    data = resp.json()
    ok = data.get("authenticated") and data.get("auth_level") == "owner"
    print(f"  Auth stub: {'OK' if ok else 'FAIL'} — {data}")
    return ok


def test_agents_list():
    """Test agent registry listing."""
    print("\n=== Agents Registry ===")
    resp = httpx.get(f"{BASE}:8004/agents", timeout=5)
    agents = resp.json().get("agents", [])
    live = [a for a in agents if not a["is_stub"]]
    stub = [a for a in agents if a["is_stub"]]
    print(f"  Total: {len(agents)}, Live: {len(live)}, Stub: {len(stub)}")
    return len(agents) > 0


def test_pipeline_text():
    """Test full text pipeline."""
    print("\n=== Full Pipeline (text) ===")
    try:
        resp = httpx.post(
            f"{BASE}:8000/process/text",
            json={
                "text": "Hello JARVIS, how are you?",
                "source_node_id": "test",
            },
            timeout=120,
        )
        data = resp.json()
        has_text = bool(data.get("text"))
        print(f"  Response: {data.get('text', 'NONE')[:200]}")
        print(f"  Has audio: {bool(data.get('audio_b64'))}")
        print(f"  Error: {data.get('error', 'none')}")
        return has_text
    except Exception as e:
        print(f"  FAIL: {e}")
        return False


def main():
    print("\nJARVIS Smoke Tests\n" + "=" * 40)

    results = {
        "health": test_health(),
        "auth": test_auth(),
        "agents": test_agents_list(),
        "pipeline": test_pipeline_text(),
    }

    print("\n" + "=" * 40)
    print("Results:")
    all_pass = True
    for name, passed in results.items():
        print(f"  {name:20s} → {'PASS' if passed else 'FAIL'}")
        if not passed:
            all_pass = False

    print(f"\n{'ALL TESTS PASSED' if all_pass else 'SOME TESTS FAILED'}")
    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
