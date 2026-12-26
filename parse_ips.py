
import requests

URLS = [
    "https://zip.cm.edu.kg/all.txt",
    "https://countrymerge.pages.dev/all.txt",
    "https://github.com/papapapapdelesia/Emilia/blob/main/Data/alive.txt",
]

TARGET_COUNTRIES = {"JP", "US", "SG", "DE"}


def main():
    result = {c: [] for c in TARGET_COUNTRIES}

    for url in URLS:
        print(f"\nDownloading: {url}")

        try:
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()

            lines = resp.text.splitlines()

            for line in lines:
                line = line.strip()

                if not line:
                    continue

                ip_port = None
                country = None

                # 格式一：IP:端口#国家
                if "#" in line:
                    try:
                        ip_port, country = line.split("#", 1)
                        ip_port = ip_port.strip()
                        country = country.strip().upper()
                    except ValueError:
                        continue

                # 格式二：IP,端口,国家,运营商
                elif "," in line:
                    parts = [p.strip() for p in line.split(",")]

                    if len(parts) < 3:
                        continue

                    ip = parts[0]
                    port = parts[1]
                    country = parts[2].upper()

                    ip_port = f"{ip}:{port}"

                else:
                    continue

                if country in TARGET_COUNTRIES:
                    result[country].append(
                        f"{ip_port}#{country}"
                    )

        except requests.RequestException as e:
            print(f"Download failed: {e}")
            continue

    # 去重并保存
    for country, items in result.items():
        items = list(dict.fromkeys(items))

        filename = f"{country.lower()}.txt"

        print(f"Writing {filename} ({len(items)} lines)")

        with open(filename, "w", encoding="utf-8") as f:
            if items:
                f.write("\n".join(items) + "\n")

    print("\nDone!")


if __name__ == "__main__":
    main()
