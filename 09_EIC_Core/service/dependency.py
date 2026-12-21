"""The lookup service that World B's service depends on. A separate, real process."""
import argparse
import asyncio
import hashlib
import json

from http_lite import serve


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--latency-ms", type=float, required=True)
    state = dict(latency=parser.parse_args().latency_ms / 1000)

    async def handle(path, query):
        if path == "/item":
            await asyncio.sleep(state["latency"])
            return 200, dict(value=hashlib.sha256(query["id"].encode()).hexdigest()[:16])
        if path == "/plant":
            state["latency"] = float(query["latency_ms"]) / 1000
            return 200, {}
        return 404, {}

    asyncio.run(serve(handle, lambda port: print(json.dumps(dict(port=port)), flush=True)))


if __name__ == "__main__":
    main()
