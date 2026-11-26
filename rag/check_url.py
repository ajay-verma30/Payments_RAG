import requests

for u in [
    "https://docs.stripe.com/disputes.md",
    "https://docs.stripe.com/disputes/how-disputes-work.md",
    "https://docs.stripe.com/disputes/responding.md",
]:
    r = requests.get(u, timeout=30)
    print(r.status_code, len(r.text.split()), "words", u)