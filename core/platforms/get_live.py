
import re
import urllib.request
import urllib.error

# Κανάλια προς παρακολούθηση
CHANNELS = {
    "supertvkorinthos": "supertvkorinthos",
    "tharriTV": "tharriTV",
    "diktyo1": "diktyo1",
    "volcanotv": "100064220132182"
}

CAPTCHA_INDICATORS = [
    "captcha",
    "checkpoint",
    "security check",
    "confirm your identity",
    "login to facebook",
    "automated behavior",
    "verify you are human"
]


def get_stream_id(page_id):

    proxy_api = f"https://r.jina.ai/https://www.facebook.com/{page_id}/live/"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    }

    try:
        print(f"[{page_id}] Αποστολή αιτήματος στο Jina Reader...")

        req = urllib.request.Request(proxy_api, headers=headers)

        with urllib.request.urlopen(req, timeout=30) as response:

            status = response.status
            content = response.read().decode(
                "utf-8", errors="ignore"
            )

            print(f"[{page_id}] HTTP Status: {status}")
            print(f"[{page_id}] Μέγεθος απάντησης: {len(content)} χαρακτήρες")

            if status != 200:
                print(f"[{page_id}] Μη αναμενόμενο HTTP status.")
                return "ERROR"

            lower_content = content.lower()

            # Έλεγχος CAPTCHA / περιορισμών
            if any(x in lower_content for x in CAPTCHA_INDICATORS):
                print(f"[{page_id}] CAPTCHA ή περιορισμός Facebook/Jina!")
                print(f"[{page_id}] Αρχή απάντησης:")
                print(content[:500])
                return "ERROR"

            # Έλεγχος για κενή ή μη αναμενόμενη απάντηση
            if len(content.strip()) < 100:
                print(f"[{page_id}] Πολύ μικρή απάντηση από Jina.")
                print(content[:500])
                return "ERROR"

            patterns = [
                r'/videos/(\d{10,20})',
                r'/watch/\?v=(\d{10,20})',
                r'videos/.*?/(\d{10,20})'
            ]

            for pattern in patterns:

                matches = re.findall(pattern, content)

                if matches:

                    unique_ids = [
                        m for m in matches
                        if m.isdigit() and m != page_id
                    ]

                    unique_ids = list(dict.fromkeys(unique_ids))

                    if unique_ids:
                        print(
                            f"[{page_id}] Εντοπίστηκε Live ID: {unique_ids[0]}"
                        )
                        return unique_ids[0]

            print(f"[{page_id}] Δεν βρέθηκε ενεργό Live ID.")
            return None

    except urllib.error.HTTPError as e:

        print(f"[{page_id}] HTTP ERROR: {e.code}")
        print(f"[{page_id}] Μήνυμα: {e.reason}")

        if e.code in (403, 429):
            print(f"[{page_id}] Πιθανός περιορισμός πρόσβασης.")

        return "ERROR"

    except urllib.error.URLError as e:

        print(f"[{page_id}] URL ERROR: {e.reason}")
        return "ERROR"

    except Exception as e:

        print(f"[{page_id}] Γενικό σφάλμα: {e}")
        return "ERROR"


if __name__ == "__main__":

    for filename_key, page_id in CHANNELS.items():

        print("\n" + "=" * 50)
        print(f"Έλεγχος καναλιού: {page_id}")
        print("=" * 50)

        stream_id = get_stream_id(page_id)

        filename = f"{filename_key}.txt"

        if stream_id == "ERROR":

            print(
                f"-> ΠΡΟΣΩΡΙΝΟ ΣΦΑΛΜΑ: "
                f"Διατηρείται το προηγούμενο αρχείο {filename}"
            )

        elif stream_id:

            with open(filename, "w", encoding="utf-8") as f:
                f.write(stream_id)

            print(f"-> Αποθηκεύτηκε το Live ID στο {filename}")

        else:

            with open(filename, "w", encoding="utf-8") as f:
                f.write("")

            print(f"-> Δεν υπάρχει Live. Καθαρίστηκε το {filename}")

    print("\nΟλοκληρώθηκε ο έλεγχος όλων των καναλιών.")
