import requests
from collections import Counter

URLS = [
    "https://zip.cm.edu.kg/all.txt",
    "https://countrymerge.pages.dev/all.txt",
    "https://raw.githubusercontent.com/papapapapdelesia/Emilia/main/Data/alive.txt",
]

TARGET_COUNTRIES = {"JP", "US", "SG", "DE"}


def parse_line(line: str):
    """解析单行，返回 (ip_port, country, reason)。解析失败返回 (None, None, 原因)"""
    line = line.strip()
    if not line:
        return None, None, "empty_line"

    ip_port = None
    country = None

    # 格式一：IP:端口#国家
    if "#" in line:
        try:
            ip_port, country = line.split("#", 1)
            ip_port = ip_port.strip()
            country = country.strip().upper()
        except ValueError:
            return None, None, "hash_split_error"

    # 格式二：IP,端口,国家,运营商
    elif "," in line:
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            return None, None, "comma_too_few_parts"
        ip = parts[0]
        port = parts[1]
        country = parts[2].upper()
        ip_port = f"{ip}:{port}"

    else:
        return None, None, "no_delimiter"

    if not ip_port or not country:
        return None, None, "empty_fields"

    return ip_port, country, "ok"


def main():
    result = {c: [] for c in TARGET_COUNTRIES}

    for url in URLS:
        print(f"\n=== Downloading: {url} ===")

        stats = {
            "total": 0,
            "parsed": 0,
            "matched": 0,
            "countries": Counter(),
            "fail_reasons": Counter(),
            "unmatched_samples": [],  # 前 5 条未命中样例
        }

        try:
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()
            lines = resp.text.splitlines()

            for line in lines:
                stats["total"] += 1
                ip_port, country, reason = parse_line(line)

                if ip_port is None or country is None:
                    stats["fail_reasons"][reason] += 1
                    if len(stats["unmatched_samples"]) < 5:
                        stats["unmatched_samples"].append(
                            (line.strip()[:120], reason)
                        )
                    continue

                stats["parsed"] += 1

                if country in TARGET_COUNTRIES:
                    stats["matched"] += 1
                    stats["countries"][country] += 1
                    result[country].append(f"{ip_port}#{country}")
                else:
                    if len(stats["unmatched_samples"]) < 5:
                        stats["unmatched_samples"].append(
                            (line.strip()[:120], f"country={country} not in targets")
                        )

        except requests.RequestException as e:
            print(f"Download failed: {e}")
            continue

    # 打印本 URL 的统计
        print(f"  总行数:       {stats['total']}")
        print(f"  解析成功:     {stats['parsed']}")
        print(f"  命中目标国:   {stats['matched']}")
        print(f"  各国命中数:   {dict(stats['countries'])}")
        print(f"  解析失败原因: {dict(stats['fail_reasons'])}")
        if stats["unmatched_samples"]:
            print("  未命中样例（前 5 条）:")
            for sample, reason in stats["unmatched_samples"]:
                print(f"    - {sample}  => {reason}")

    # 去重并保存
    for country, items in result.items():
        items = list(dict.fromkeys(items))
        filename = f"{country.lower()}.txt"
        print(f"\nWriting {filename} ({len(items)} lines)")
        with open(filename, "w", encoding="utf-8") as f:
            if items:
                f.write("\n".join(items) + "\n")

    print("\nDone!")


if __name__ == "__main__":
    main()
