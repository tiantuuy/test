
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
        print(f"Downloading data: {url}")

        try:
            resp = requests.get(url, timeout=60)
            resp.raise_for_status()

            lines = resp.text.splitlines()

            for line in lines:
                line = line.strip()

                if not line or "#" not in line:
                    continue

                try:
                    ip_port, country = line.split("#", 1)
                except ValueError:
                    continue

                country = country.strip().upper()

                if country in TARGET_COUNTRIES:
                    result[country].append(f"{ip_port.strip()}#{country}")

        except requests.RequestException as e:
            print(f"Download failed: {url}")
            print(f"Error: {e}")
            continue

    # 去重并保存
    for country, items in result.items():
        # 保留原始顺序，删除重复 IP
        items = list(dict.fromkeys(items))

        filename = f"{country.lower()}.txt"

        print(f"Writing {filename} ({len(items)} lines)")

        with open(filename, "w", encoding="utf-8") as f:
            if items:
                f.write("\n".join(items) + "\n")

    print("Done.")


if __name__ == "__main__":
    main()
