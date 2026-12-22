"""Generate the README from tracked solution files. No external packages."""
from pathlib import Path, PurePosixPath
import re, subprocess, unicodedata
from urllib.parse import quote
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[1]
PLATFORM = "baekjoon"
CONFIG = {
    "baekjoon": ("Baekjoon", "백준", "https://www.acmicpc.net/",
                 "Bronze Silver Gold Platinum Diamond Ruby Unrated".split()),
    "programmers": ("Programmers", "프로그래머스", "https://school.programmers.co.kr/learn/challenges",
                    list("012345")),
}
LANG = {
    "py":"Python", "py3":"Python", "cpp":"C++", "cc":"C++", "cxx":"C++", "c":"C",
    "java":"Java", "js":"JavaScript", "mjs":"JavaScript", "ts":"TypeScript",
    "sql":"SQL", "kt":"Kotlin", "kts":"Kotlin", "cs":"C#", "swift":"Swift",
    "go":"Go", "rs":"Rust", "rb":"Ruby", "php":"PHP", "scala":"Scala",
    "r":"R", "dart":"Dart", "hs":"Haskell", "lua":"Lua", "sh":"Shell",
    "pl":"Perl", "pas":"Pascal", "d":"D", "jl":"Julia", "fs":"F#",
}

def tracked():
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    return [p.decode("utf-8") for p in files.split(b"\0") if p]

def render(files, platform=PLATFORM):
    title, prefix, url, order = CONFIG[platform]
    levels = defaultdict(set)
    languages = defaultdict(set)
    solved = set()
    for raw in files:
        path = PurePosixPath(unicodedata.normalize("NFC", raw))
        if len(path.parts) != 4 or path.parts[0] != prefix:
            continue
        _, level, folder, _ = path.parts
        match = re.match(r"^([0-9]+)\.", folder)
        lang = LANG.get(path.suffix[1:].lower())
        if not match or not lang:
            continue
        problem = match[1]
        levels[level].add(problem)
        languages[lang].add(problem)
        solved.add(problem)

    def level_key(s):
        return (order.index(s) if s in order else len(order), s)

    def table(label, rows):
        return [f"| {label} | 문제 수 |", "|---|---:|"] + [
            f"| {name} | {len(ids):,} |" for name, ids in rows
        ]

    rows = []
    for level in sorted(levels, key=level_key):
        label = "Lv. " + level if platform == "programmers" and level.isdigit() else level
        label = re.sub(r"[^0-9a-zA-Z가-힣. _+-]", "", label) or "기타"
        link = "./" + quote(prefix) + "/" + quote(level, safe="") + "/"
        rows.append((f"[{label}]({link})", levels[level]))
    langs = sorted(languages.items(), key=lambda item: (-len(item[1]), item[0]))
    summary = f"**총 {len(solved):,}문제** · [풀이 목록](./{quote(prefix)}/) · [{prefix}]({url})"
    lines = [f"# {title}", "", summary, "", "## 난이도별 풀이", "",
             *table("난이도", rows), "", "## 사용 언어", "", *table("언어", langs),
             "", "문제 번호를 기준으로 집계합니다. 여러 언어로 푼 문제는 전체에서 한 번, 각 언어에서 한 번씩 셉니다."]
    return "\n".join(lines)+"\n"

if __name__ == "__main__":
    (ROOT/"README.md").write_text(render(tracked()), encoding="utf-8")
