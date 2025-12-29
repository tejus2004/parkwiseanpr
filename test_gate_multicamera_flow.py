"""
Test gate opening using EXACT same code path as multi_camera_infer.py
This simulates the exact gate control logic from the real system
"""

import time
import yaml
from src.firebase_gate import control_gate, test_connection


def test_gate_with_multicamera_logic():
    """
    Test gate opening using the EXACT same logic as multi_camera_infer.py
    This replicates lines 464-476 from multi_camera_infer.py
    """
    
    print("=" * 70)
    print("  GATE CONTROL TEST - Multi-Camera Infer Flow")
    print("=" * 70)
    
    # Load config (same as multi_camera_infer.py)
    print("\n📋 Loading configuration...")
    with open("configs/config.yaml") as f:
        cfg = yaml.safe_load(f)
    
    firebase_cfg = cfg.get("firebase", {})
    firebase_enabled = firebase_cfg.get("enabled", True)
    auto_close_delay = firebase_cfg.get("auto_close_delay", 10)
    
    print(f"   Firebase enabled: {firebase_enabled}")
    print(f"   Auto-close delay: {auto_close_delay}s")
    
    # Test connection (same as multi_camera_infer.py line 633-638)
    print("\n🔌 Testing Firebase connection...")
    if firebase_enabled:
        if test_connection():
            print("✅ Firebase REST reachable - Gate control enabled")
        else:
            print("⚠️  Firebase REST not reachable - Gate control disabled")
            firebase_enabled = False
            return False
    else:
        print("⚠️  Firebase disabled in config")
        return False
    
    # Simulate detection with matched plate (same as multi_camera_infer.py line 464-476)
    print("\n🚗 Simulating vehicle detection...")
    
    # Test variables (as they would be in multi_camera_infer.py)
    matched_plate = {
        "id": "test-id-123",
        "vehicle_number": "TN38DF5194"
    }
    ok = True  # Valid detection
    time_since_detection = 5.0  # OCR_DELAY_SECONDS passed
    OCR_DELAY_SECONDS = 1.5
    camera_type = "in"
    plate_text = "TN38DF5194"
    
    print(f"   Vehicle: {plate_text}")
    print(f"   Camera: {camera_type}")
    print(f"   Matched: {matched_plate is not None}")
    print(f"   Time since detection: {time_since_detection}s")
    
    # Track last gate open time (same as multi_camera_infer.py)
    last_gate_open_time = {}
    
    # EXACT SAME GATE CONTROL LOGIC AS MULTI_CAMERA_INFER.PY (lines 464-476)
    print("\n🚪 Executing gate control logic (EXACT same code)...")
    print("-" * 70)
    
    if matched_plate and ok and firebase_enabled and time_since_detection >= OCR_DELAY_SECONDS:
        vehicle_number = matched_plate.get("vehicle_number", plate_text)
        # Prevent rapid gate toggling - only open if last open was > 10 seconds ago
        current_time = time.time()
        last_open = last_gate_open_time.get(vehicle_number, 0)

        if current_time - last_open > 10:  # 10 second cooldown per plate
            print(f"   Calling: control_gate('{vehicle_number}', '{camera_type}', True)")
            success = control_gate(vehicle_number, camera_type, True)
            if success:
                last_gate_open_time[vehicle_number] = current_time
                print(f"✅ Gate opened for {vehicle_number} at {camera_type} camera")
                print("\n" + "=" * 70)
                print("  SUCCESS - Gate should be opening now!")
                print("=" * 70)
                
                # Wait and show status
                print(f"\n⏳ Waiting {auto_close_delay}s for auto-close...")
                for i in range(auto_close_delay, 0, -1):
                    print(f"   {i}s remaining...", end="\r")
                    time.sleep(1)
                print()
                
                return True
            else:
                print("❌ Gate control failed")
                return False
        else:
            print(f"⚠️  Cooldown active - last open was {current_time - last_open:.1f}s ago")
            return False
    else:
        print("❌ Gate control conditions not met:")
        print(f"   - matched_plate: {matched_plate is not None}")
        print(f"   - ok: {ok}")
        print(f"   - firebase_enabled: {firebase_enabled}")
        print(f"   - time_since_detection >= OCR_DELAY: {time_since_detection >= OCR_DELAY_SECONDS}")
        return False


def main():
    """Run the test"""
    try:
        print("\n🧪 Testing gate control with EXACT multi_camera_infer.py logic\n")
        success = test_gate_with_multicamera_logic()
        
        if success:
            print("\n✅ Test completed successfully!")
            print("   If the physical gate didn't open, the issue is with:")
            print("   1. Hardware not reading from Firebase")
            print("   2. Hardware wiring/motor connection")
            print("   3. Physical barriers or safety switches")
        else:
            print("\n❌ Test failed - check configuration and Firebase connection")
        
        return success
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted")
        return False
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    import sys
    result = main()
    sys.exit(0 if result else 1)
