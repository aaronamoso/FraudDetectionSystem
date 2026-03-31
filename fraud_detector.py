from collections import deque
import pandas as pd
import numpy as np

# SLIDING WINDOW


class SlidingWindow:
    # Tracks transaction velocity within a time window for fraud detection.

    def __init__(self, max_txns=3, time_window_sec=200):
        self.max_txns = max_txns
        self.time_window = time_window_sec
        self.transactions = deque()

    def check(self, amount, timestamp):
        # Check if current transaction exceeds velocity threshold.
        # Remove old transactions outside the time window
        while self.transactions and (timestamp - self.transactions[0][1]) > self.time_window:
            self.transactions.popleft()

        self.transactions.append((amount, timestamp))
        return len(self.transactions) >= self.max_txns


# HASH MAP (backlist lookup) to track known fraudulent accounts
class FraudHashMap:
    def __init__(self):
        self.flagged_cards = {}  # DS Hash Map

    def flag_card(self, card_id, reason):
        self.flagged_cards[card_id] = reason

    def is_flagged(self, card_id):
        return card_id in self.flagged_cards  # 0(1) lookup

# GRAPH + BFS


class AccountGraph:
    # Graph of account relationships for fraud ring detection using BFS.

    def __init__(self):
        self.graph = {}

    def add_connection(self, account1, account2):
        # Add undirected edge between two accounts.
        self.graph.setdefault(account1, set()).add(account2)
        self.graph.setdefault(account2, set()).add(account1)

    def find_suspicious_cluster(self, node):
        # Find cluster size using BFS traversal.
        visited, queue = set(), deque([node])
        while queue:
            current_account = queue.popleft()
            if current_account not in visited:
                visited.add(current_account)
                queue.extend(self.graph.get(current_account, set()) - visited)
        return len(visited)


class FraudDetector:
    # Orchestrates all fraud detection data structures (sliding window, hash map, graph).

    def __init__(self, df):
        self.df = df
        self.hashmap = FraudHashMap()
        self.graph = AccountGraph()
        self.results = []

    def build_graph(self):
        # Link cards that share the same billing address (addr1)
        # This simulates a fraud ring sharing an address
        grouped = self.df.groupby('addr1')['card1'].apply(list)
        for cards in grouped:
            for card_idx1 in range(len(cards)):
                for card_idx2 in range(card_idx1 + 1, len(cards)):
                    self.graph.add_connection(
                        cards[card_idx1], cards[card_idx2])

    def compute_anomaly_score(self, velocity_flag, graph_flag, amount):
        score = 0

        # Factor 1: Velocity (sliding window) — worth 40 points
        if velocity_flag:
            score += 40

        # Factor 2: Graph cluster (connected to fraud ring) — worth 35 points
        if graph_flag:
            score += 35

        # Factor 3: High transaction amount — worth up to 25 points
        if amount > 1000:
            score += 25
        elif amount > 500:
            score += 15
        elif amount > 200:
            score += 5

        return min(score, 100)  # cap at 100

    def run(self):
        print("Building account graph...")
        self.build_graph()

        print("Scanning transactions...")
        velocity_windows = {}

        for _, transaction_row in self.df.iterrows():
            card_id = transaction_row['card1']
            transaction_amount = transaction_row['TransactionAmt']
            transaction_timestamp = transaction_row['TransactionDT']
            fraud_label = transaction_row['isFraud']

            if card_id not in velocity_windows:
                velocity_windows[card_id] = SlidingWindow()

            velocity_flagged = velocity_windows[card_id].check(
                transaction_amount, transaction_timestamp)
            cluster_size = self.graph.find_suspicious_cluster(card_id)
            cluster_flagged = cluster_size > 5

            anomaly_score = self.compute_anomaly_score(
                velocity_flagged, cluster_flagged, transaction_amount)

            if self.hashmap.is_flagged(card_id):
                verdict = "FLAGGED (blacklist)"
            elif anomaly_score >= 40:
                self.hashmap.flag_card(card_id, "score threshold")
                verdict = "FLAGGED"
            else:
                verdict = "safe"

            self.results.append({
                'card': card_id,
                'amount': transaction_amount,
                'verdict': verdict,
                'actual': 'fraud' if fraud_label == 1 else 'legit',
                'anomaly_score': anomaly_score,
                'velocity_flag': velocity_flagged,
                'graph_flag': cluster_flagged,
            })

        return pd.DataFrame(self.results)


# RUN IT
if __name__ == "__main__":
    print("Loading random sample of dataset...")
    full_dataset = pd.read_csv('train_transaction.csv')
    transaction_data = full_dataset.sample(
        n=1500, random_state=None).reset_index(drop=True)
    transaction_data = transaction_data[['card1', 'TransactionAmt', 'TransactionDT',
                                         'addr1', 'isFraud']].dropna()

    detector = FraudDetector(transaction_data)
    detection_results = detector.run()

    # Summary stats
    flagged_transactions = detection_results[detection_results['verdict'] != 'safe']
    print(f"\n--- Results ---")
    print(f"Total transactions scanned : {len(detection_results)}")
    print(f"Flagged as suspicious      : {len(flagged_transactions)}")
    print(
        f"Actual frauds in dataset   : {detection_results[detection_results['actual'] == 'fraud'].shape[0]}")
    print(f"\nSample flagged transactions:")
    print(flagged_transactions[['card', 'amount',
          'verdict', 'actual']].head(10).to_string())

    detection_results.to_csv('fraud_results.csv', index=False)
    print("\nResults saved to fraud_results.csv")
