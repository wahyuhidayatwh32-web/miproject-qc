#!/usr/bin/env python3
"""Inspect and semantically diff Mine-imator .miproject files.

Born from a real animation-studio QC workflow: before trusting a
programmatic edit to a project file, verify that exactly the intended
keyframe values changed and nothing else did. Timeline order in the
file is NOT stable across editor re-saves, so timelines are matched by
identity (model part + parent chain), never by array position.
"""
import argparse
import json
import sys
from pathlib import Path


def load_project(path):
    data = Path(path).read_bytes()
    try:
        return json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"{path}: not a JSON .miproject file ({exc})")


def timeline_identity(timeline, by_id):
    """Stable identity: model part name plus its parent chain."""
    parts = []
    node = timeline
    seen = set()
    while node is not None and id(node) not in seen:
        seen.add(id(node))
        parts.append(node.get("model_part_name") or node.get("type") or "?")
        node = by_id.get(node.get("parent"))
    return " > ".join(reversed(parts))


def index_timelines(project):
    timelines = project.get("timelines", [])
    by_id = {t.get("id"): t for t in timelines if t.get("id") is not None}
    indexed = {}
    for timeline in timelines:
        key = timeline_identity(timeline, by_id)
        if key in indexed:  # keep duplicates visible instead of merging
            key = f"{key}#{timeline.get('id')}"
        indexed[key] = timeline
    return indexed


def summarize(project):
    lines = []
    for key in ("format", "created_in", "project_name", "author"):
        if key in project:
            lines.append(f"{key}: {project[key]}")
    video = project.get("video") or {}
    if video:
        lines.append(
            "video: {w}x{h} @ {fps} fps".format(
                w=video.get("width"), h=video.get("height"),
                fps=video.get("tempo") or video.get("fps")))
    indexed = index_timelines(project)
    lines.append(f"timelines: {len(indexed)}")
    for name in sorted(indexed):
        frames = indexed[name].get("keyframes") or {}
        lines.append(f"  {name}: {len(frames)} keyframe(s) "
                     f"at {sorted(frames, key=lambda f: int(f))}")
    return "\n".join(lines)


def diff_projects(a, b):
    """Semantic diff: report only value changes, ignore array order."""
    changes = []
    for key in sorted(set(a) | set(b)):
        if key == "timelines":
            continue
        if a.get(key) != b.get(key):
            changes.append(f"project.{key}: {a.get(key)!r} -> {b.get(key)!r}")
    ia, ib = index_timelines(a), index_timelines(b)
    for name in sorted(set(ia) | set(ib)):
        if name not in ia:
            changes.append(f"timeline added: {name}")
            continue
        if name not in ib:
            changes.append(f"timeline removed: {name}")
            continue
        ka = ia[name].get("keyframes") or {}
        kb = ib[name].get("keyframes") or {}
        for frame in sorted(set(ka) | set(kb), key=lambda f: int(f)):
            va, vb = ka.get(frame), kb.get(frame)
            if va == vb:
                continue
            if va is None:
                changes.append(f"{name} f{frame}: keyframe added {vb}")
            elif vb is None:
                changes.append(f"{name} f{frame}: keyframe removed {va}")
            else:
                for prop in sorted(set(va) | set(vb)):
                    if va.get(prop) != vb.get(prop):
                        changes.append(
                            f"{name} f{frame} {prop}: "
                            f"{va.get(prop)!r} -> {vb.get(prop)!r}")
    return changes


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p_sum = sub.add_parser("summary", help="summarize one project")
    p_sum.add_argument("project")
    p_diff = sub.add_parser("diff", help="semantic diff of two projects")
    p_diff.add_argument("before")
    p_diff.add_argument("after")
    p_diff.add_argument("--expect", type=int, default=None,
                        help="exit 1 unless exactly N changes are found")
    args = parser.parse_args(argv)

    if args.command == "summary":
        print(summarize(load_project(args.project)))
        return 0
    changes = diff_projects(load_project(args.before),
                            load_project(args.after))
    for change in changes:
        print(change)
    print(f"{len(changes)} change(s)")
    if args.expect is not None and len(changes) != args.expect:
        print(f"expected {args.expect} change(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
