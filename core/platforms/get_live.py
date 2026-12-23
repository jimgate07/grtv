import urllib.request

url = "https://r.jina.ai/https://www.facebook.com/100063815432884/live"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
html_or_md = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")

print("Length:", len(html_or_md))
print(html_or_md[:1200])
