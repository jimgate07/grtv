import re
import time
import urllib.request

CHANNELS = {
    "epirustv1": "epirustv1",
    "supertvkorinthos": "supertvkorinthos",
    "corfuchannel": "corfuchannel",
    "ilektratv": "100063542305429",
    "lychnos": "lychnos",
    "astratelevision": "astratelevision",
    "deltatv.gr": "deltatv.gr",
    "mesogeiostv": "mesogeiostv",
    "vimatv": "100063980712662",
    "centertv": "centertv",
    "tv4egr": "tv4egr",
    "starvoreiouellados": "100063815432884",
    "besttv": "bestkalamata",
    "verginacy": "Verginatvcy.cy",
    "tharriTV": "tharriTV",
    "diktyo1": "diktyo1",
    "volcanotv": "100064220132182",
}

def get_stream_id(page_id):
    proxy_api = f"https://r.jina.ai/https://www.facebook.com/{page_id}/live/"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    }

    try:
        req = urllib.request.Request(proxy_api, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as response:
            content = response.read().decode("utf-8", errors="ignore")

            lower = content.lower()
            if "captcha" in lower or "markdown content:\n" in lower and content.strip().endswith("Markdown Content:"):
                print(f"[{page_id}] Μπλοκάρισμα/CAPTCHA από το Facebook.")
                return None, True

            patterns = [
                r"/videos/(\d{10,20})",
                r"/watch/\?v=(\d{10,20})",
                r"videos/.*?/(\d{10,20})",
            ]

            for pattern in patterns:
                matches = re.findall(pattern, content)
                if matches:
                    unique_ids = [m for m in matches if m.isdigit() and m != page_id]
                    unique_ids = list(dict.fromkeys(unique_ids))
                    if unique_ids:
                        print(f"[{page_id}] Εντοπίστηκε ενεργό Live ID: {unique_ids[0]}")
                        return unique_ids[0], False

            print(f"[{page_id}] Δεν βρέθηκε ενεργό live ID.")
            return None, False

    except Exception as e:
        print(f"[{page_id}] Σφάλμα σύνδεσης: {e}")
        return None, True

if __name__ == "__main__":
    for filename_key, page_id in CHANNELS.items():
        print(f"Έλεγχος για τη σελίδα: {page_id}...")
        stream_id, blocked = get_stream_id(page_id)

        filename = f"{filename_key}.txt"
        if stream_id:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(stream_id)
            print(f"-> Αποθηκεύτηκε στο {filename}\n")
        elif blocked:
            print(f"-> Κόλλησε σε μπλοκάρισμα. Το {filename} έμεινε ως είχε.\n")
        else:
            with open(filename, "w", encoding="utf-8") as f:
                f.write("")
            print(f"-> Δεν υπάρχει live. Το αρχείο {filename} καθαρίστηκε.\n")

        time.sleep(2)
