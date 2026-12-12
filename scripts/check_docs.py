#!/usr/bin/env python3
"""静态检查：Markdown 相对链接、JSON 可解析性、技能 frontmatter 名称、任务标签一致性。

只用标准库，CI 与本地都能跑：python3 scripts/check_docs.py
退出码 0 表示通过，1 表示有问题。
"""

from __future__ import annotations

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")

problems: list[str] = []


def check_links() -> None:
    for dirpath, _, filenames in os.walk(ROOT):
        if ".git" in dirpath.split(os.sep):
            continue
        for name in filenames:
            if not name.endswith(".md"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
            for match in re.finditer(r"\]\(([^)]+)\)", text):
                target = match.group(1).strip()
                if not target or target.startswith(("http://", "https://", "#", "mailto:")):
                    continue
                target = target.split("#", 1)[0]
                if not target:
                    continue
                resolved = os.path.normpath(os.path.join(dirpath, target))
                if not os.path.exists(resolved):
                    rel = os.path.relpath(path, ROOT)
                    problems.append(f"断链: {rel} -> {target}")


def check_json() -> None:
    for dirpath, _, filenames in os.walk(ROOT):
        if ".git" in dirpath.split(os.sep):
            continue
        for name in filenames:
            if not name.endswith(".json"):
                continue
            path = os.path.join(dirpath, name)
            try:
                with open(path, encoding="utf-8") as fh:
                    json.load(fh)
            except Exception as exc:  # noqa: BLE001
                problems.append(f"JSON 解析失败: {os.path.relpath(path, ROOT)}: {exc}")


def check_frontmatter() -> None:
    if not os.path.isdir(SKILLS):
        problems.append("缺少 skills/ 目录")
        return
    for skill in sorted(os.listdir(SKILLS)):
        skill_dir = os.path.join(SKILLS, skill)
        skill_md = os.path.join(skill_dir, "SKILL.md")
        if not os.path.isdir(skill_dir):
            continue
        if not os.path.exists(skill_md):
            problems.append(f"缺少 {skill}/SKILL.md")
            continue
        with open(skill_md, encoding="utf-8") as fh:
            head = fh.read(4000)
        match = re.search(r"^name:\s*(\S+)\s*$", head, re.MULTILINE)
        if not match:
            problems.append(f"{skill}/SKILL.md 缺少 name 字段")
        elif match.group(1) != skill:
            problems.append(f"name 与目录名不一致: {skill} -> {match.group(1)}")


def check_task_labels() -> None:
    project = os.path.join(SKILLS, "stm32f1-project", "assets")
    tasks_path = os.path.join(project, "tasks.json")
    launch_path = os.path.join(project, "launch.json")
    if not os.path.exists(tasks_path):
        return
    with open(tasks_path, encoding="utf-8") as fh:
        tasks = json.load(fh).get("tasks", [])
    labels = {t.get("label") for t in tasks}
    for task in tasks:
        dep = task.get("dependsOn")
        for item in [dep] if isinstance(dep, str) else (dep or []):
            if item not in labels:
                problems.append(f"tasks.json dependsOn 不存在: {item}")
    if os.path.exists(launch_path):
        with open(launch_path, encoding="utf-8") as fh:
            configs = json.load(fh).get("configurations", [])
        for cfg in configs:
            pre = cfg.get("preLaunchTask")
            if pre and pre not in labels:
                problems.append(f"launch.json preLaunchTask 不存在: {pre}")


def main() -> int:
    check_links()
    check_json()
    check_frontmatter()
    check_task_labels()
    if problems:
        print(f"发现 {len(problems)} 个问题：")
        for item in problems:
            print(" -", item)
        return 1
    print("检查通过：链接、JSON、frontmatter、任务标签均一致。")
    return 0


if __name__ == "__main__":
    sys.exit(main())