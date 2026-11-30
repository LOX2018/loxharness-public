"""Read and pin upstream evidence without installing or executing upstream code."""

import concurrent.futures
import hashlib
import json
import subprocess
from pathlib import Path
import urllib.request


ROOT = Path(__file__).resolve().parent
SOURCES = {
    "bytedance/deer-flow": [
        "docs/guide/projects.md",
        "docs/guide/subagents.md",
        "docs/guide/api-and-client.md",
        "docs/guide/observability.md",
        "examples/deerflow-extension-agent-teams/README.md",
        "backend/docs/API.md",
        "backend/pyproject.toml",
        "Install.md",
    ],
    "deer-flow/llm-space": [
        "docs/core-concepts.md",
        "package.json",
        "apps/web/package.json",
        "apps/server/package.json",
        "apps/server/README.md",
    ],
}


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "LoxHarness-research"})
    with urllib.request.urlopen(request, timeout=40) as response:
        return response.read()


def main():
    manifest = {"repositories": []}
    for repo, paths in SOURCES.items():
        # Public API quotas are shared; Git's read-only ref lookup needs no token.
        remote = subprocess.check_output(
            ["git", "-c", "http.sslBackend=openssl", "ls-remote",
             f"https://github.com/{repo}.git", "refs/heads/main"],
            text=True, timeout=60,
        )
        sha = remote.split()[0]
        entry = {"repository": repo, "commit": sha, "files": []}

        def inspect(path):
            url = f"https://raw.githubusercontent.com/{repo}/{sha}/{path}"
            try:
                content = fetch(url)
            except Exception as error:
                return {"path": path, "url": url, "error": str(error)}
            destination = ROOT / "upstream" / repo / path
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(content)
            return {
                "path": path,
                "url": url,
                "sha256": hashlib.sha256(content).hexdigest(),
                "bytes": len(content),
            }

        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            entry["files"] = list(pool.map(inspect, paths))
        manifest["repositories"].append(entry)
    output = ROOT / "upstream-manifest.json"
    output.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
