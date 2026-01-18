import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from services.grading_calculator import GradingCalculator

def test_calculator():
    calc = GradingCalculator(index_map={0: "test_joint"})
    
    user_frame = [[0, 0, 0], [10, 10, 10]] # 2 joints
    model_frame = [[0, 0, 0], [0, 0, 0]]
    
    # Joint 0: dist 0
    # Joint 1: dist sqrt(10^2+10^2+10^2) = sqrt(300) = 17.32...
    
    thresholds = {1: 5.0} # Joint 1 threshold 5.0
    default_thresh = 1.0
    
    total, bad = calc.calculate_frame_error(user_frame, model_frame, thresholds, default_thresh)
    
    print(f"Total Error: {total}")
    print(f"Bad Joints: {bad}")
    
    assert len(bad) == 1
    assert bad[0]['name'] == "unknown_1" # 1 not in map
    assert bad[0]['index'] == 1
    assert bad[0]['threshold'] == 5.0
    assert bad[0]['error'] > 5.0
    
    print("Test passed!")

if __name__ == "__main__":
    test_calculator()
