import re
import urllib.parse
import urllib.request

CHANNELS = {
    "supertvkorinthos": "supertvkorinthos",
    "tharriTV": "tharriTV",
    "diktyo1": "diktyo1",
    "volcanotv": "100064220132182",
}

def build_proxy_urls(target_url: str):
    encoded = urllib.parse.quote(target_url, safe="")
    return [
        ("jina", f"https://r.jina.ai/{target_url}"),
        ("replynodes", f"https://md.replynodes.com/{target_url}"),
        ("allorigins", f"https://api.allorigins.win/raw?url={encoded}"),
    ]

def looks_blocked(content: str, lower: str) -> bool:
    markers = [
        "requiring captcha",
        "checkpoint",
        "login_form",
        "you must log in",
        "πρέπει να συνδεθείτε",
        "cookie/consent",
    ]
    if any(m in lower for m in markers):
        return True
    if "markdown content:\n\n" in lower and len(content.strip()) < 300:
        return True
    return False

def get_stream_id(page_id: str):
    target_url = f"https://www.facebook.com/{page_id}/live/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    saw_block_or_error = False

    for proxy_name, proxy_url in build_proxy_urls(target_url):
        try:
            req = urllib.request.Request(proxy_url, headers=headers)
            with urllib.request.urlopen(req, timeout=20) as response:
                content = response.read().decode("utf-8", errors="ignore")
                lower = content.lower()
                found = [w for w in ["captcha", "checkpoint", "login", "log in", "σύνδεση", "live", "/videos/"] if w in lower]
                print(f"[{page_id} | {proxy_name}] HTTP {response.status} | Μήκος: {len(content)} | Δείκτες: {found}")

                if looks_blocked(content, lower):
                    print(f"[{page_id} | {proxy_name}] Μπλόκο/CAPTCHA/login wall.")
                    saw_block_or_error = True
                    continue

                patterns = [
                    r"/videos/(\d{10,20})",
                    r"/watch/\?v=(\d{10,20})",
                    r"videos/.*?/(\d{10,20})",
                ]
                for pattern in patterns:
                    matches = re.findall(pattern, content)
                    unique_ids = [m for m in matches if m.isdigit() and m != page_id]
                    unique_ids = list(dict.fromkeys(unique_ids))
                    if unique_ids:
                        print(f"[{page_id} | {proxy_name}] Βρέθηκε Live ID: {unique_ids[0]}")
                        return "OK", unique_ids[0]

                # Αν γύρισε τεράστιο HTML του Facebook χωρίς video IDs, μάλλον είναι soft-block
                if len(content) > 100000 and "facebook" in lower:
                    print(f"[{page_id} | {proxy_name}] Μεγάλο HTML χωρίς video IDs (πιθανό soft-block).")
                    saw_block_or_error = True
                    continue

                return "NO_LIVE", None

        except Exception as e:
            print(f"[{page_id} | {proxy_name}] Σφάλμα: {e}")
            saw_block_or_error = True

    return ("ERROR" if saw_block_or_error else "NO_LIVE"), None

if __name__ == "__main__":
    for filename_key, page_id in CHANNELS.items():
        print(f"Έλεγχος για τη σελίδα: {page_id}...")
        status, stream_id = get_stream_id(page_id)
        filename = f"{filename_key}.txt"

        if status == "OK" and stream_id:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(stream_id)
            print(f"-> Αποθηκεύτηκε στο {filename}\n")
        elif status == "NO_LIVE":
            with open(filename, "w", encoding="utf-8") as f:
                f.write("")
            print(f"-> Δεν υπάρχει live. Το αρχείο {filename} καθαρίστηκε.\n")
        else:
            print(f"-> Προσωρινό σφάλμα/μπλόκο. Το {filename} έμεινε ως είχε.\n")
