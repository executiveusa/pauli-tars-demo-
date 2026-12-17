#!/usr/bin/env python3
"""
BARS × SandBase MAGI-2 Video Adapter (sandai/magi-2).
Official API: POST https://api.sandbase.ai/v1/run  |  Poll: GET https://api.sandbase.ai/v1/run/{id}
Reads SANDBASE_API_KEY from environment (never hardcoded, never printed).

Safety:
- DRY-RUN by default (validates payload & shows cost without spending credits).
- Pass --apply to submit a real paid MAGI-2 render (from $0.38/run).
- Pass --test-free to verify SandBase auth using deepseek/deepseek-v4.1-flash:free ($0).
"""
import argparse
import json
import os
import sys
import time
import urllib.request

BASE = "https://api.sandbase.ai/v1"


def _key() -> str:
    k = os.environ.get("SANDBASE_API_KEY", "").strip()
    if not k:
        raise RuntimeError("SANDBASE_API_KEY is not set in environment")
    return k


def _req(path: str, method: str = "GET", body: dict | None = None, timeout: int = 20) -> dict:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    req = urllib.request.Request(
        BASE + path,
        data=data,
        headers={"Authorization": f"Bearer {_key()}", "Content-Type": "application/json"},
        method=method,
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_magi2_payload(
    prompt: str,
    duration: int = 10,
    aspect_ratio: str = "9:16",
    generate_audio: bool = True,
    images: list[str] | None = None,
    videos: list[str] | None = None,
    audios: list[str] | None = None,
    image: str | None = None,
    end_image: str | None = None,
    seed: int | None = None,
) -> dict:
    if not (4 <= duration <= 30):
        raise ValueError("MAGI-2 duration must be between 4 and 30 seconds")
    if aspect_ratio not in ("21:9", "16:9", "4:3", "1:1", "3:4", "9:16"):
        raise ValueError(f"Unsupported aspect_ratio: {aspect_ratio}")
    has_frames = bool(image or end_image)
    has_refs = bool(images or videos or audios)
    if has_frames and has_refs:
        raise ValueError("MAGI-2 cannot combine first/last frames (image/end_image) with references (images/videos/audios)")
    if end_image and not image:
        raise ValueError("end_image requires image")

    payload = {
        "model": "sandai/magi-2",
        "prompt": prompt[:15000],
        "duration": int(duration),
        "resolution": "1080p",
        "aspect_ratio": aspect_ratio,
        "generate_audio": bool(generate_audio),
        "watermark": False,
    }
    if image:
        payload["image"] = image
    if end_image:
        payload["end_image"] = end_image
    if images:
        payload["images"] = images[:10]
    if videos:
        payload["videos"] = videos[:5]
    if audios:
        payload["audios"] = audios[:5]
    if seed is not None:
        payload["seed"] = int(seed)
    return payload


def run_magi2(payload: dict, poll: bool = True, timeout_s: int = 300) -> dict:
    submitted = _req("/run", method="POST", body=payload)
    run_id = submitted.get("id") or submitted.get("run_id")
    if not poll or not run_id:
        return submitted
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        st = _req(f"/run/{run_id}", method="GET")
        status = str(st.get("status", "")).lower()
        if status in ("completed", "succeeded", "failed", "canceled"):
            return st
        time.sleep(3)
    return {"id": run_id, "status": "timeout"}


def test_free() -> dict:
    res = _req(
        "/chat/completions",
        method="POST",
        body={
            "model": "deepseek/deepseek-v4.1-flash:free",
            "messages": [{"role": "user", "content": "Say OK"}],
            "max_tokens": 8,
        },
    )
    return {"ok": True, "model": res.get("model"), "id": res.get("id")}


def main():
    p = argparse.ArgumentParser(description="BARS SandBase MAGI-2 Video Director")
    p.add_argument("--test-free", action="store_true", help="Test SANDBASE_API_KEY using free model ($0)")
    p.add_argument("--prompt", default="", help="Video prompt (supports @Image1, @Video1, @Audio1 and timestamps)")
    p.add_argument("--duration", type=int, default=10, help="4-30 seconds (default 10)")
    p.add_argument("--aspect-ratio", default="9:16", help="Default 9:16 for Shorts/Reels")
    p.add_argument("--image", default="", help="Optional first frame URL")
    p.add_argument("--end-image", default="", help="Optional last frame URL")
    p.add_argument("--ref-image", action="append", default=[], help="Reference image URL (up to 10)")
    p.add_argument("--ref-audio", action="append", default=[], help="Reference audio URL (up to 5)")
    p.add_argument("--apply", action="store_true", help="Actually submit paid MAGI-2 render (default is dry-run)")
    args = p.parse_args()

    if args.test_free:
        print(json.dumps(test_free(), indent=2))
        return 0

    if not args.prompt.strip():
        print("Error: --prompt is required", file=sys.stderr)
        return 1

    payload = build_magi2_payload(
        prompt=args.prompt.strip(),
        duration=args.duration,
        aspect_ratio=args.aspect_ratio,
        image=args.image or None,
        end_image=args.end_image or None,
        images=args.ref_image or None,
        audios=args.ref_audio or None,
    )
    if not args.apply:
        print(json.dumps({
            "mode": "DRY_RUN_ZERO_SPEND",
            "endpoint": f"{BASE}/run",
            "sanbase_key_present": bool(os.environ.get("SANDBASE_API_KEY")),
            "payload": payload,
            "note": "Re-run with --apply to execute paid MAGI-2 render (from $0.38/run).",
        }, indent=2))
        return 0

    print(json.dumps(run_magi2(payload), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
