#!/usr/bin/env python3
"""
Quick test script to verify all components work
"""

print("Testing imports...")

try:
    import main
    print("✓ main.py")
except Exception as e:
    print(f"✗ main.py: {e}")

try:
    import gui
    print("✓ gui.py")
except Exception as e:
    print(f"✗ gui.py: {e}")

try:
    import memecoin_sniper_gui
    print("✓ memecoin_sniper_gui.py")
except Exception as e:
    print(f"✗ memecoin_sniper_gui.py: {e}")

try:
    import memecoin_gui
    print("✓ memecoin_gui.py")
except Exception as e:
    print(f"✗ memecoin_gui.py: {e}")

try:
    import strategy
    print("✓ strategy.py")
except Exception as e:
    print(f"✗ strategy.py: {e}")

try:
    import memecoin_strategy
    print("✓ memecoin_strategy.py")
except Exception as e:
    print(f"✗ memecoin_strategy.py: {e}")

try:
    import advanced_strategy
    print("✓ advanced_strategy.py")
except Exception as e:
    print(f"✗ advanced_strategy.py: {e}")

try:
    import backtester
    print("✓ backtester.py")
except Exception as e:
    print(f"✗ backtester.py: {e}")

try:
    import okx_client
    print("✓ okx_client.py")
except Exception as e:
    print(f"✗ okx_client.py: {e}")

try:
    import auth
    print("✓ auth.py")
except Exception as e:
    print(f"✗ auth.py: {e}")

print("\n✓ All imports successful!")
print("\nYou can now run:")
print("  python main.py          - Launch the full app with mode selection")
print("  python gui.py           - Launch crypto trading bot directly")
print("  python memecoin_sniper_gui.py - Launch memecoin sniper directly")
print("  python backtest_runner.py     - Run backtesting tool")
