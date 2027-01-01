"""Read QTrade tool metadata via JSON POST. Never calls the paid endpoint."""
import json
import sys
import urllib.error
import urllib.request

VERSION = "2025-11-25"


def post(method, params, seq, agent="qtrade-agent-services"):
    body = dict(jsonrpc="2.0", method=method, params=params)
    if seq is not None:
        body["id"] = seq
    headers = {"Content-Type": "application/json", "User-Agent": agent,
               "Accept": "application/json, text/event-stream", "MCP-Protocol-Version": VERSION}
    req = urllib.request.Request("https://api.qtrade.top/mcp", json.dumps(body).encode(), headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            if seq is None and response.status == 202:
                return
            if response.status != 200 or response.headers.get_content_type() != "application/json":
                raise ValueError("Expected JSON. Stop without replaying the request.")
            reply = json.load(response)
    except urllib.error.HTTPError as exc:
        if exc.code == 405:
            raise ValueError("Check POST /mcp. Do not retry GET or replay paid calls.") from exc
        raise
    if (reply.get("id") != seq or "error" in reply or
            not isinstance(reply.get("result"), dict) or reply["result"].get("isError")):
        raise ValueError(f"{method} failed. Check tools/list and service ID.")
    return reply["result"]


def discover(service, agent="qtrade-agent-services"):
    info = post("initialize", dict(protocolVersion=VERSION, capabilities={},
                clientInfo=dict(name="qtrade-discovery", version="1.0")), 1, agent)
    if info["protocolVersion"] != VERSION or "tools" not in info["capabilities"]:
        raise ValueError("Incompatible MCP capabilities")
    post("notifications/initialized", {}, None, agent)
    tools = post("tools/list", {}, 2, agent)["tools"]
    if "describe_service" not in {t["name"] for t in tools}:
        raise ValueError("Missing describe_service")
    result = post("tools/call", dict(name="describe_service", arguments={"id": service}), 3, agent)
    item = json.loads(result["content"][0]["text"])
    if item["id"] != service:
        raise ValueError("Unexpected service")
    return {k: item[k] for k in ("id", "endpoint", "requiredFields", "usd")}


if __name__ == "__main__":
    print(json.dumps(discover(sys.argv[1] if len(sys.argv) > 1 else "perp-carry"), indent=2))
