#!/usr/bin/env python3
"""Build papers.json for /awesome-mmdr/ from the Awesome-Multimodal-Deep-Research README.

    python3 build_data.py ~/code/Awesome-Multimodal-Deep-Research/README.md

The README is the source of truth. The site groups its topics into browsing
modules (MODULES below); every README topic must belong to exactly one.
"""
import datetime, json, re, sys

MODULES = [
    ("Benchmarks", ["Text Deep Research Benchmarks", "Multimodal Search Benchmarks", "Video Search Benchmarks",
                    "Report Generation Benchmarks", "Knowledge-Intensive Generation Benchmarks",
                    "General and Perception Evaluation"]),
    ("Training Data", ["Training Data"]),
    ("Search Agents", ["Multimodal Search Agents", "Text Deep Research Agents", "Video Deep Research Agents"]),
    ("Generation, Perception and Reports", ["Search-Augmented Generation Agents", "Search-Augmented Perception",
                                            "Multimodal Report Generation"]),
    ("Memory and Research Agents", ["Memory and Context Management", "Automated Research Agents"]),
    ("Industry and Related Work", ["Industry Systems and Model Cards", "Other Related Work"]),
    ("Surveys", ["Surveys"]),
]
# Dataset links for training sets (public Hugging Face pages).
DATA_EXTRA = {
    "2506.20670": "https://huggingface.co/datasets/lmms-lab/FVQA",
    "2206.01718": "https://huggingface.co/datasets/HuggingFaceM4/A-OKVQA",
    "1906.00067": "https://huggingface.co/datasets/lmms-lab/OK-VQA",
}

src = open(sys.argv[1] if len(sys.argv) > 1 else "README.md", encoding="utf-8").read()
sec_group = {s: g for g, ss in MODULES for s in ss}
readme_secs = re.findall(r"(?m)^### (.+)$", src[src.index("## 📖 Paper List"):])
assert sorted(readme_secs) == sorted(sec_group), (set(readme_secs) ^ set(sec_group))

def field(e, name):
    f = re.search(r"\*\*" + re.escape(name) + r":\*\* (.+)", e)
    return f.group(1).strip() if f else ""

def link(e, name):
    f = re.search(r"\*\*" + re.escape(name) + r":\*\* \[[^\]]*\]\(([^)]+)\)", e)
    return f.group(1) if f else ""

papers = []
for block in re.split(r"(?m)^### ", src)[1:]:
    sec = block.split("\n", 1)[0].strip()
    if sec not in sec_group:
        continue
    for e in re.split(r"(?m)^(?=🔹 )", block):
        if not e.startswith("🔹"):
            continue
        m = re.match(r"🔹 \[(.+?)\]\((.+?)\)\n", e)
        title, url = m.group(1), m.group(2)
        aid = re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", url)
        aid = aid.group(1) if aid else ""
        code = link(e, "Official Code")
        repo = re.search(r"img\.shields\.io/github/stars/([^?]+)\?", e)
        repo = repo.group(1) if repo else ""
        ab = re.search(r"<summary>Expand</summary>\s*\n\s*(.+?)\n\s*</details>", e, re.S)
        g = sec_group[sec]
        typ = "Training Data" if g == "Training Data" else "Benchmark" if g == "Benchmarks" else ""
        venue = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", field(e, "Publisher"))
        if not aid and venue in ("arXiv.org", ""):
            venue = "GitHub" if "github.com" in url else "Product page" if g == "Industry and Related Work" else "Other"
        papers.append({
            "section": sec, "group": g, "title": title, "url": url, "arxiv": aid,
            "authors": field(e, "Authors"), "date": field(e, "Date") or "",
            "venue": venue, "type": typ,
            "tldr": re.sub(r"<!--.*?-->", "", field(e, "TL;DR")).strip().strip("_"),
            "abstract": " ".join(ab.group(1).split()) if ab else "",
            "code": code, "repo": repo,
            "project": link(e, "Project Page"), "data": link(e, "Data") or DATA_EXTRA.get(aid, ""),
            "alias": bool(re.match(r".+? \(from .+\)$", title)),
        })

groups = [{"name": g, "sections": ss} for g, ss in MODULES]
out = {"groups": groups, "papers": papers, "updated": datetime.date.today().isoformat()}
json.dump(out, open("papers.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
uniq = len({p["arxiv"] or p["url"] for p in papers})
print(len(papers), "entries,", uniq, "unique papers,", len(sec_group), "topics;",
      "no date:", [p["title"] for p in papers if not p["date"]])
