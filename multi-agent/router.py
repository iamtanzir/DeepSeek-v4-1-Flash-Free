#!/usr/bin/env python3
"""Capability router: pick the best available model for a task and device.

Usage:
  python multi-agent/router.py --profile mac-12gb --task code
  python multi-agent/router.py --profile mac-32gb --task payload
  python multi-agent/router.py --profile mac-256gb --task vision
  python multi-agent/router.py --profile mac-256gb --task video
  python multi-agent/router.py --profile mac-12gb --task anything --image

The first available model in task_routes is used. Fallback is automatic when
the preferred model is not in the profile model list.
"""

import argparse
import json
import os

CONFIG = os.path.join(os.path.dirname(__file__), "router-config.json")


def route(profile_name, task, has_image=False):
    cfg = json.load(open(CONFIG, encoding="utf-8"))
    if profile_name not in cfg["profiles"]:
        raise SystemExit("Unknown profile: " + profile_name + " | use: " + ", ".join(cfg["profiles"]))
    available = set(cfg["profiles"][profile_name]["models"])

    prof = cfg["profiles"][profile_name]
    if has_image:
        preferred = cfg["task_routes"]["vision"] + cfg["task_routes"]["general"]
    else:
        preferred = prof.get("task_overrides", {}).get(task)
        if not preferred:
            preferred = cfg["task_routes"].get(task, cfg["task_routes"]["general"])
        preferred = list(preferred) + cfg["task_routes"]["general"]

    chosen = next((m for m in preferred if m in available), None)
    skipped = [m for m in preferred if m not in available]
    if not chosen:
        raise SystemExit("No compatible model in profile " + profile_name)

    prof = cfg["profiles"][profile_name]
    print("profile : " + profile_name)
    print("task    : " + task + (" + image" if has_image else ""))
    print("model   : " + chosen)
    print("loading : " + prof["loading"])
    node_name = prof.get("model_node", {}).get(chosen)
    if node_name:
        node = prof["nodes"][node_name]
        print("node    : " + node_name)
        print("endpoint: " + node["endpoint"])
    if skipped:
        print("fallback skipped: " + ", ".join(skipped))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--profile", required=True)
    p.add_argument("--task", default="general")
    p.add_argument("--image", action="store_true")
    a = p.parse_args()
    route(a.profile, a.task, a.image)
