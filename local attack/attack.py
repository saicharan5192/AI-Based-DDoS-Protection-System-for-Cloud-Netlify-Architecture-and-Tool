import requests
import time
import threading
import random

# =============================================================
# DDoS ATTACK SIMULATION SCRIPT
# Pattern: every 50 requests → 30-35 are high-speed attack
#          requests that ML model will detect and block.
#          Remaining 15-20 are normal-looking (benign cover).
# =============================================================

URL = "https://render-21yz.onrender.com/log"

TOTAL_CYCLES   = 20    # how many 50-request cycles to run
ATTACK_THREADS = 10    # parallel threads for attack burst

sent_attack  = 0
sent_benign  = 0
errors       = 0
lock         = threading.Lock()

ATTACK_AGENTS = [
    "python-requests/2.28.0",
    "curl/7.88.1",
    "Wget/1.21",
    "Go-http-client/1.1",
    "Java/17.0.1",
]

BENIGN_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_0) AppleWebKit/605.1.15 Safari/605.1.15",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15",
]

# ── Send ONE attack request (fast, no delay) ─────────────────
def send_attack_request():
    global sent_attack, errors
    try:
        requests.post(
            URL,
            headers={
                "Content-Type":   "application/json",
                "User-Agent":     random.choice(ATTACK_AGENTS),
                # Same IP simulated via header — high frequency
            },
            json={
                "page": "https://streamvibef0f1.netlify.app/",
                "time": time.time(),
                "type": "attack"
            },
            timeout=5
        )
        with lock:
            sent_attack += 1
            total = sent_attack + sent_benign
            print(
                f"\r  [ATTACK] {sent_attack} attack | [BENIGN] {sent_benign} normal"
                f" | Total: {total}",
                end="", flush=True
            )
    except Exception:
        with lock:
            errors += 1

# ── Send ONE benign request (slower, normal browser) ─────────
def send_benign_request():
    global sent_benign
    try:
        requests.post(
            URL,
            headers={
                "Content-Type": "application/json",
                "User-Agent":   random.choice(BENIGN_AGENTS),
            },
            json={
                "page": "https://streamvibef0f1.netlify.app/",
                "time": time.time(),
                "type": "normal"
            },
            timeout=5
        )
        with lock:
            sent_benign += 1
    except Exception:
        pass

# ── Attack burst: 30-35 requests fired in parallel ───────────
def attack_burst(count):
    threads = []
    for _ in range(count):
        t = threading.Thread(target=send_attack_request)
        threads.append(t)
        t.start()
        time.sleep(random.uniform(0.005, 0.015))  # very fast → triggers ML
    for t in threads:
        t.join()

# ── Benign burst: 15-20 requests fired slowly ────────────────
def benign_burst(count):
    for _ in range(count):
        send_benign_request()
        time.sleep(random.uniform(0.05, 0.15))   # slower → looks normal

# ─────────────────────────────────────────────────────────────
print("=" * 55)
print("  DDoS ATTACK SIMULATION — MIXED TRAFFIC MODE")
print("=" * 55)
print(f"  Target   : {URL}")
print(f"  Pattern  : 50 requests per cycle")
print(f"             30-35 = ATTACK (ML should catch these)")
print(f"             15-20 = BENIGN (normal users)")
print(f"  Cycles   : {TOTAL_CYCLES}")
print(f"  Total    : ~{TOTAL_CYCLES * 50} requests")
print("=" * 55)
print()

for cycle in range(1, TOTAL_CYCLES + 1):
    attack_count = random.randint(30, 35)
    benign_count = 50 - attack_count

    print(f"\n  Cycle {cycle}/{TOTAL_CYCLES} → "
          f"{attack_count} attack + {benign_count} benign")

    # Send attack requests first (burst) then benign
    attack_burst(attack_count)
    benign_burst(benign_count)

    # Small pause between cycles
    time.sleep(random.uniform(0.5, 1.0))

print()
print()
print("=" * 55)
print("  SIMULATION COMPLETE")
print(f"  Attack requests sent : {sent_attack}")
print(f"  Benign requests sent : {sent_benign}")
print(f"  Errors               : {errors}")
print()
print("  Check your dashboard:")
print("  → Attack rows should show FLAGGED / BLOCKED")
print("  → Benign rows should show ALLOWED")
print("=" * 55)