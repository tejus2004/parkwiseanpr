"""
Test script for Firebase gate control
Tests connectivity, read, write, and gate control operations
"""

import time
import sys
from src.firebase_gate import (
    test_connection,
    get_gate_status,
    open_gate,
    close_gate,
    control_gate,
    BASE_URL
)


def print_header(text):
    """Print a formatted header"""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def test_firebase():
    """Run comprehensive Firebase tests"""
    
    print_header("Firebase Realtime Database Test")
    print(f"Base URL: {BASE_URL}\n")
    
    # Test 1: Connection
    print_header("Test 1: Connection Test")
    connected = test_connection()
    if connected:
        print("✅ SUCCESS: Firebase is reachable")
    else:
        print("❌ FAILED: Cannot reach Firebase")
        print("   Check your internet connection or Firebase URL")
        return False
    
    # Test 2: Read current status
    print_header("Test 2: Read Current Gate Status")
    status = get_gate_status()
    print(f"Current barrier state: {status.get('state', 'N/A')}")
    print(f"Current barrier command: {status.get('command', 'N/A')}")
    
    # Test 3: Open gate
    print_header("Test 3: Open Gate Command")
    success = open_gate()
    if success:
        print("✅ SUCCESS: Open command sent")
        time.sleep(1)
        status = get_gate_status()
        print(f"   Verification - State: {status.get('state')}, Command: {status.get('command')}")
    else:
        print("❌ FAILED: Could not send open command")
        return False
    
    # Test 4: Close gate
    print_header("Test 4: Close Gate Command")
    time.sleep(2)
    success = close_gate()
    if success:
        print("✅ SUCCESS: Close command sent")
        time.sleep(1)
        status = get_gate_status()
        print(f"   Verification - State: {status.get('state')}, Command: {status.get('command')}")
    else:
        print("❌ FAILED: Could not send close command")
        return False
    
    # Test 5: Control gate interface (entry simulation)
    print_header("Test 5: Control Gate Interface (Entry Simulation)")
    success = control_gate("TN38DF5194", "in", True)
    if success:
        print("✅ SUCCESS: Entry gate control worked")
        time.sleep(1)
        status = get_gate_status()
        print(f"   Verification - State: {status.get('state')}, Command: {status.get('command')}")
    else:
        print("❌ FAILED: Entry gate control failed")
        return False
    
    # Test 6: Auto-close simulation
    print_header("Test 6: Auto-Close After 5 Seconds")
    print("Waiting 5 seconds before auto-close...")
    for i in range(5, 0, -1):
        print(f"   {i}...", end="\r")
        time.sleep(1)
    print()
    success = close_gate()
    if success:
        print("✅ SUCCESS: Auto-close worked")
        status = get_gate_status()
        print(f"   Verification - State: {status.get('state')}, Command: {status.get('command')}")
    else:
        print("❌ FAILED: Auto-close failed")
        return False
    
    # Final summary
    print_header("Test Summary")
    print("✅ All tests passed!")
    print("\nFirebase Realtime Database is working correctly.")
    print("Your gate control system should function properly.")
    
    return True


if __name__ == "__main__":
    try:
        success = test_firebase()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
