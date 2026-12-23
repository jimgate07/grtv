import re
from playwright.sync_api import sync_playwright

PAGE_ID = "supertvkorinthos"
URL = f"https://www.facebook.com/{PAGE_ID}/live/"

def get_stream_id_playwright(page_id=PAGE_ID):
    url = f"https://www.facebook.com/{page_id}/live/"

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                locale="el-GR",
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/124.0.0.0 Safari/537.36"
                ),
            )
            page = context.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(5000)

            final_url = page.url
            html = page.content()
            text = page.inner_text("body")
            browser.close()

        blocked = any(
            k in text.lower()
            for k in ["captcha", "checkpoint", "log in", "sign up", "σύνδεση"]
        )

        patterns = [
            r"/videos/(\d{10,20})",
            r"/watch/\?v=(\d{10,20})",
            r"videos/.*?/(\d{10,20})",
            r"/live/(\d{10,20})",
        ]

        matches = []
        for pattern in patterns:
            matches.extend(re.findall(pattern, html + " " + final_url))

        unique_ids = [m for m in dict.fromkeys(matches) if m.isdigit() and m != page_id]

        print(f"Final URL: {final_url}")
        print(f"Blocked/Login hint: {blocked}")
        print(f"Found IDs: {unique_ids[:5]}")

        return (unique_ids[0] if unique_ids else None), blocked

    except Exception as e:
        print(f"[{page_id}] Σφάλμα: {e}")
        return None, True

if __name__ == "__main__":
    stream_id, blocked = get_stream_id_playwright()
    if stream_id:
        print(f"-> Εντοπίστηκε Live ID: {stream_id}")
    elif blocked:
        print("-> Μπλοκάρισμα/login. Το αρχείο έμεινε ως είχε.")
    else:
        print("-> Δεν βρέθηκε Live ID.")
