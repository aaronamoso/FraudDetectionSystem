#!/usr/bin/env python3
# Quick test to verify all imports and basic functionality.

import sys
print("Testing imports and basic functionality...")

try:
    from fraud_detector import FraudDetector, SlidingWindow, FraudHashMap, AccountGraph
    print("✓ fraud_detector imports successful")

    # Test basic instantiation
    sw = SlidingWindow(max_txns=3)
    print("✓ SlidingWindow instantiated")

    hm = FraudHashMap()
    print("✓ FraudHashMap instantiated")

    ag = AccountGraph()
    print("✓ AccountGraph instantiated")

    print("\n✅ All tests passed! Code is ready for demo.")
    sys.exit(0)

except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
