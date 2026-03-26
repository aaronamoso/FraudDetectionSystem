from collections import deque
import time


# Sliding window (Velocity detection) to track transactions within a time frame
class SlidingWindow:
    def __init__(self, max_txns, time_window_sec):
        self, max_txns = max_txns # e.g., 3 transactions
        self.time_window = time_window_sec #e.g. 120 seconds
        self.transactions = deque() 
        
    def add_transaction(self, amount, timestamp):

        # Remove old transactions outside the time window
        while self.transactions and (timestamp - self.transactions[0][1]) > self.time_window:
            self.transactions.popleft()

        self.transactions.append((amount, timestamp))

        # Flag if too many transactions in the window
        if len(self.transactions) > self.max_txns:
            return True  # Potential fraud detected = FGLAGGED
        return False  # No fraud detected = SAFE
    
# Hash Map (backlist lookup) to track known fraudulent accounts
class FraudHashMap:
    def __init__(self):
        self.flagged_cards = {} # DS Hash Map

    def flag_card(self, card_id, reason):
        self.flagged_cards[card_id] = reason

    def is_flagged(self, card_id):
        return card_id in self.flagged_cards # 0(1) lookup
    
    def get_reason(self, card_id):
        return self.flagged_cards.get(card_id, 'Not flagged')
    
# Graph - Account relationship mapping)
class AccountGraph:
    def __init__(self):
        self.graph = {} # DS: Adjacency list (Graph)
    
    def add_connection(self, acc1, acc2, reason):
        if acc1 not in self.graph:
            self.graph[acc1] = []
        if acc2 not in self.graph:
            self.graph[acc2] = []
        self.graph[acc1].append((acc2, reason))
        self.graph[acc2].append((acc1, reason))

    def find_suspicious_cluster(self, start_acc):
        # BFS traversal to find all connected accounts
        visited = set()
        queue = deque([start_acc])
        cluster = []

        while queue:
            acc = queue.popleft()
            if acc not in visited:
                visited.add(acc)
                cluster.append(acc)
                for neighbor, reason in self.graph.get(acc, []):
                    if neighbor not in visited:
                        queue.append(neighbor)
        return cluster
    
    