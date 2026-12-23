import re
import time
import urllib.request
import urllib.error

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

PATTERNS = [
    r"/videos/(\d{10,20})",
    r"/watch/\?v=(\d{10,20})",
    r"videos/.*?/(\d{10,20})",
    r"/live/(\d{10,20})",
]

def get_stream_id(page_id, debug=False):
    fb_url = f"https://www.facebook.com/{page_id}/live/"
    proxy_api = f"https://r.jina.ai/{fb_url}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "text/plain,text/html,*/*;q=0.8",
    }

    try:
        req = urllib.request.Request(proxy_api, headers=headers)
        with urllib.request.urlopen(req, timeout=25) as response:
            content = response.read().decode("utf-8", errors="ignore")

        if debug:
            with open(f"debug_{page_id}.txt", "w", encoding="utf-8") as df:
                df.write(content[:15000])

        # Γρήγορος έλεγχος για μπλοκάρισμα / login wall
        lower = content.lower()
        if not content.strip() or "log in" in lower or "login" in lower or "checkpoint" in lower:
            print(f"[{page_id}] Πιθανό login/block ή κενή απάντηση από proxy.")
            return None, "blocked_or_empty"

        for pattern in PATTERNS:
            matches = re.findall(pattern, content)
            if matches:
                unique_ids = [m for m in matches if m.isdigit() and m != page_id]
                unique_ids = list(dict.fromkeys(unique_ids))
                if unique_ids:
                    print(f"[{page_id}] Εντοπίστηκε Live ID: {unique_ids[0]}")
                    return unique_ids[0], "ok"

        print(f"[{page_id}] Δεν βρέθηκε ενεργό live ID.")
        return None, "no_live"

    except urllib.error.HTTPError as e:
        print(f"[{page_id}] HTTP σφάλμα {e.code} από proxy.")
        return None, f"http_{e.code}"
    except Exception as e:
        print(f"[{page_id}] Σφάλμα σύνδεσης: {e}")
        return None, "error"

if __name__ == "__main__":
    for idx, (filename_key, page_id) in enumerate(CHANNELS.items()):
        print(f"Έλεγχος για τη σελίδα: {page_id}...")
        stream_id, status = get_stream_id(page_id, debug=(idx == 0))
        filename = f"{filename_key}.txt"

        if status == "ok" and stream_id:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(stream_id)
            print(f"-> Αποθηκεύτηκε στο {filename}\n")
        elif status == "no_live":
            with open(filename, "w", encoding="utf-8") as f:
                f.write("")
            print(f"-> Δεν υπάρχει live. Το αρχείο {filename} καθαρίστηκε.\n")
        else:
            print(f"-> Προσωρινό σφάλμα ({status}). Το {filename} έμεινε ως είχε.\n")

        # Μικρή παύση για να μην κόβει ο proxy μαζικά αιτήματα
        time.sleep(1.5)
