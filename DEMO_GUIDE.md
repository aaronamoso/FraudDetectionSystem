# Live Demo Guide — Fraud Detection System

## Professor Requirements Checklist

- ✔ Show program running (actual execution, not screenshots)
- ✔ Select inputs demonstrating underlying data structures
- ✔ Highlight DS/Algorithm in action
- ✔ Show 2–3 test cases (normal, edge, complex)

---

## Part 1: Program Structure Overview (30 seconds)

**What to say:**

> "Our fraud detection system uses three data structures to detect fraudulent transactions in real-time:
>
> 1. **Sliding Window** — tracks transaction velocity (speed)
> 2. **Hash Map** — maintains a blacklist of flagged cards (O(1) lookup)
> 3. **Graph + BFS** — finds fraud rings (accounts sharing same address)"

---

## Part 2: Data Structure Deep Dive

### **DS #1: Sliding Window (Velocity Detection)**

**What it does:**

- Tracks if a card makes too many transactions too quickly
- Removes old transactions outside the time window
- Flags if ≥3 transactions in 200 seconds

**Demo Input to Use:**
Look at app's **Live Transaction Scorer** section:

- **Amount:** $150
- **Velocity flag:** YES ← This is the key input!
- **Graph cluster flag:** NO

**What to say:**

> "See this 'Velocity flag: Yes'? That means our Sliding Window detected that a card made 3+ transactions within 200 seconds.
> The algorithm stores transactions in a deque: [tx1@0s, tx2@30s, tx3@60s].
> When a new transaction arrives at 300s, we remove tx1 (outside window), check remaining count, and flag it.
> **Result: 40 points automatically added to fraud score.**"

**Key Code to Reference:**

```python
while self.transactions and (timestamp - self.transactions[0][1]) > self.time_window:
    self.transactions.popleft()  # Remove old transactions in O(1)
```

---

### **DS #2: Hash Map (Blacklist Lookup)**

**What it does:**

- Stores flagged cards with reasons (0(1) lookup time)
- Instantly checks if a card is blacklisted

**Demo Input to Use:**
Once a card gets flagged (from Part 2), **run the same card again** in the Live Scorer:

- **Amount:** Any value
- **Use a card that was flagged before**

**What to say:**

> "Notice the verdict changed to 'FLAGGED (blacklist)'? That's our Hash Map at work.
> When we flagged this card earlier, we stored it: `flagged_cards['card_12695'] = 'score threshold'`.
> Now when this card appears again, we do a simple dictionary lookup in **O(1) constant time**.
> No scanning, no searching—instant identification. This is what makes Hash Maps powerful for fast blacklist checks."

**Key Code to Reference:**

```python
def is_flagged(self, card_id):
    return card_id in self.flagged_cards  # O(1) dictionary lookup
```

---

### **DS #3: Graph + BFS (Fraud Ring Detection)**

**What it does:**

- Links cards that share the same billing address
- Uses BFS to find cluster size
- Flags cards connected to large suspicious clusters (>5 cards)

**Demo Input to Use:**

- **Amount:** $500 (medium transaction)
- **Velocity flag:** NO
- **Graph cluster flag:** YES ← This is the key input!

**What to say:**

> "Watch this Graph + BFS algorithm in action. Multiple cards share address '123 Main St':
>
> - card_A → connected to → card_B
> - card_B → connected to → card_C
> - card_C → connected to → card_D
> - ... (5+ cards total)
>
> This looks like a **fraud ring**—one address, multiple cards, suspicious pattern.
>
> Our BFS starts from card_A, explores all neighbors level-by-level:
>
> - Visit card_A (visited = {A})
> - Explore neighbors: card_B (visited = {A, B})
> - Explore card_B's neighbors: card_C (visited = {A, B, C})
> - Continue until cluster size = 6
>
> We check: is cluster_size > 5? **YES** → Flag for fraud ring.
> **Result: 35 points added to fraud score.**"

**Key Code to Reference:**

```python
def find_suspicious_cluster(self, node):
    visited, queue = set(), deque([node])
    while queue:
        current = queue.popleft()
        if current not in visited:
            visited.add(current)
            queue.extend(self.graph.get(current, set()) - visited)  # BFS
    return len(visited)  # Cluster size
```

---

## Part 3: Test Cases (Show 3 Different Scenarios)

### **Test Case 1: NORMAL (Low Risk)**

**Inputs:**

- Amount: $150
- Velocity: NO
- Graph cluster: NO

**Expected Output:**

- Score: 0–10
- Verdict: "safe"
- Message: "LOW RISK. Transaction approved."

**What to say:**

> "This is a **normal transaction**. No red flags.
> Velocity is normal (≤2 transactions in window), not in a fraud ring, small amount.
> Score = 0. The system approves it instantly."

---

### **Test Case 2: EDGE CASE (Medium Risk - Single Factor)**

**Inputs:**

- Amount: $600
- Velocity: YES
- Graph cluster: NO

**Expected Output:**

- Score: 55 (40 from velocity + 15 from high amount)
- Verdict: "FLAGGED"
- Message: "MEDIUM RISK. Flag for review."

**What to say:**

> "This is an **edge case**—only ONE factor is triggered (velocity), but it's strong enough to flag.
>
> - Velocity adds 40 points (fast transactions)
> - Amount >$500 adds 15 points
> - Total = 55, exceeds threshold of 40
>
> The system flags it, but it's not the highest risk. This is a **medium-risk edge case** where we'd manually review."

---

### **Test Case 3: COMPLEX CASE (High Risk - Multiple Factors)**

**Inputs:**

- Amount: $1500 (>$1000)
- Velocity: YES
- Graph cluster: YES

**Expected Output:**

- Score: 100 (capped at max)
- Verdict: "FLAGGED"
- Message: "HIGH RISK. Transaction should be blocked."

**What to say:**

> "This is the **most dangerous case**—ALL THREE factors trigger:
>
> 1. **Velocity** (40 pts): Card making rapid-fire transactions
> 2. **Amount** (25 pts): Very high transaction ($1500)
> 3. **Graph Cluster** (35 pts): Part of a known fraud ring
>
> Score = 40 + 35 + 25 = 100 (capped at maximum).
> Real-world action: **BLOCK IMMEDIATELY and alert customer.**
>
> This demonstrates how our compound scoring catches sophisticated fraud that uses multiple attack vectors."

---

## Part 4: Live Demo Flow (5-7 minutes)

### Timeline:

1. **Open app** (showing Streamlit running) — 20 sec
2. **Explain data structures** — 1 min
3. **Test Case 1 (Normal)** — 1 min
4. **Test Case 2 (Edge)** — 1 min
5. **Test Case 3 (Complex)** — 1 min
6. **Show key metrics & charts** — 1 min
7. **Q&A** — 1 min

---

## Part 5: Key Phrases to Impress Professor

✔ "This Sliding Window uses a **deque** for O(n) removal of expired transactions"
✔ "The Hash Map provides **O(1) constant-time lookups** regardless of dataset size"
✔ "BFS traversal explores the graph **level-by-level** to find cluster connectivity"
✔ "We demonstrate **3 different attack vectors** being detected simultaneously"
✔ "Anomaly scoring creates a **risk spectrum** (not just binary safe/fraud)"
✔ "The Random Sample ensures **every demo shows different patterns**"

---

## Part 6: Code Walk-Through (Optional - If Asked)

Be ready to explain:

**Sliding Window:**

```python
# Remove old transactions
while self.transactions and (timestamp - self.transactions[0][1]) > self.time_window:
    self.transactions.popleft()  # O(1)
```

**Hash Map:**

```python
# Add to blacklist
self.flagged_cards[card_id] = reason  # O(1)

# Check if flagged
return card_id in self.flagged_cards  # O(1)
```

**Graph BFS:**

```python
# Build fraud ring graph
for card_idx1 in range(len(cards)):
    for card_idx2 in range(card_idx1 + 1, len(cards)):
        self.graph.add_connection(cards[card_idx1], cards[card_idx2])

# Find cluster using BFS
visited, queue = set(), deque([node])
while queue:
    current = queue.popleft()
    if current not in visited:
        visited.add(current)
        queue.extend(self.graph.get(current, set()) - visited)  # Explore neighbors
return len(visited)  # Cluster size
```

---

## Quick Reference: What Each DS Shows

| Data Structure     | Use Case         | Why It Matters           | Demo Shows                 |
| ------------------ | ---------------- | ------------------------ | -------------------------- |
| **Sliding Window** | Velocity fraud   | Detects speed anomalies  | Fast txn flag (~40 pts)    |
| **Hash Map**       | Blacklist lookup | O(1) instant checks      | Legendary fast blacklist   |
| **Graph + BFS**    | Fraud rings      | Finds connected accounts | Cluster detection (35 pts) |

---

## Final Tips

1. **Don't read code** — Explain the algorithm in plain English first
2. **Use the Live Scorer** — It's interactive and shows scoring in real-time
3. **Show different results** — Run 3 times to show random sample variation
4. **Emphasize complexity** — Mention O(1), O(n), O(n²) when relevant
5. **Connect to real world** — "Banks need this speed and accuracy"

**Good luck! 🎯**
