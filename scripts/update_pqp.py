#!/usr/bin/env python3
"""
从 LTA 官网自动获取最新 PQP，写入 pqp.json。
Fetch latest PQP from LTA's official "COE Bidding Results" PDF and write pqp.json.

来源 Source: https://www.lta.gov.sg/content/ltagov/en/who_we_are/statistics_and_publications/statistics.html
（文件 M11-COE_Results_XXXX_XXXX.pdf 里每月有一行 "PQP for <Month> <Year>"）
"""
import json, re, subprocess, sys, tempfile, urllib.request, datetime, os

STATS_PAGE = "https://www.lta.gov.sg/content/ltagov/en/who_we_are/statistics_and_publications/statistics.html"
BASE = "https://www.lta.gov.sg"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pqp.json")
MONTHS = {m: i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
UA = {"User-Agent": "Mozilla/5.0 (compatible; pqp-updater)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def find_pdf_url():
    page = get(STATS_PAGE).decode("utf-8", "ignore")
    links = set(re.findall(r'href="([^"]*M11-COE_Results_(\d{4})_(\d{4})\.pdf)"', page))
    if not links:
        raise RuntimeError("在 LTA 页面上找不到 COE Results PDF 链接")
    href = max(links, key=lambda l: int(l[2]))[0]   # 年份最新的那份
    return href if href.startswith("http") else BASE + href


def parse(text):
    """返回 (pqp, qp)
    pqp = {"2026-12": {"A":..,"B":..,"C":..,"D":..}}           每月 PQP
    qp  = {"2026-12": {"A":[第1期, 第2期], "B":[..], ...}}      每期 COE 价格 (Quota Premium)
    """
    pqp, qp = {}, {}
    cur = None  # 目前所在的投标月份
    for line in text.splitlines():
        mm = re.match(r"\s*([A-Z][a-z]{2})-(\d{4})\s+Quota\b", line)
        if mm and mm.group(1) in MONTHS:
            cur = f"{mm.group(2)}-{MONTHS[mm.group(1)]:02d}"
            continue
        if cur and re.match(r"\s*Quota Premium\b", line):
            v = [int(x.replace(",", "")) for x in re.findall(r"\$([\d,]+)", line)]
            if len(v) >= 10:      # 两期都开了
                qp[cur] = {"A": v[0:2], "B": v[2:4], "C": v[4:6], "D": v[6:8]}
            elif len(v) >= 5:     # 只开了第 1 期
                qp[cur] = {"A": v[0:1], "B": v[1:2], "C": v[2:3], "D": v[3:4]}
            continue
        m = re.search(r"PQP\d?\s+for\s+([A-Z][a-z]{2})\s+(\d{4})(.*)", line)
        if not m or m.group(1) not in MONTHS:
            continue
        nums = [int(x.replace(",", "")) for x in re.findall(r"\$([\d,]+)", m.group(3))]
        if len(nums) < 4:
            continue  # 还没公布
        a, b, c, d = nums[:4]
        if not all(1000 <= v <= 1_000_000 for v in (a, b, c)) or not (100 <= d <= 200_000):
            continue
        pqp[f"{m.group(2)}-{MONTHS[m.group(1)]:02d}"] = {"A": a, "B": b, "C": c, "D": d}
    return pqp, qp


def main():
    pdf_url = find_pdf_url()
    print("PDF:", pdf_url)
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "coe.pdf")
        open(p, "wb").write(get(pdf_url))
        text = subprocess.run(["pdftotext", "-layout", p, "-"],
                              capture_output=True, text=True, check=True).stdout
    data, qp = parse(text)
    if not data:
        raise RuntimeError("PDF 里读不到任何 PQP")
    months = sorted(data)[-6:]   # 只保留最近 6 个月
    result = {
        "source": "LTA – COE Bidding Results (" + pdf_url + ")",
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "months": {k: data[k] for k in months},
        # 最近 4 个月每一期的 COE 价格，用来预测下个月 PQP
        "qp": {k: qp[k] for k in sorted(qp)[-4:]},
    }
    # 只有数字变了才写文件（避免每天都产生新提交）
    try:
        old = json.load(open(OUT, encoding="utf-8"))
        if old.get("months") == result["months"] and old.get("qp") == result["qp"]:
            print("PQP 没有变化 No change. Latest:", months[-1], data[months[-1]])
            return
    except Exception:
        pass
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print("已更新 Updated. Latest:", months[-1], data[months[-1]])


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("更新失败 Update failed:", e, file=sys.stderr)
        sys.exit(1)
