import numpy as np

class GradingCalculator:
    # Default map based on the 13-joint structure
    DEFAULT_INDEX_MAP = {
        0: "hip", 1: "right_shoulder", 2: "right_elbow", 3: "right_wrist",
        4: "left_shoulder", 5: "left_elbow", 6: "left_wrist", 7: "right_hip",
        8: "right_knee", 9: "right_ankle", 10: "left_hip", 11: "left_knee", 12: "left_ankle"
    }

    def __init__(self, index_map=None):
        self.index_map = index_map if index_map else self.DEFAULT_INDEX_MAP
        # Reverse map for name -> index lookup
        self.name_to_index = {v: int(k) for k, v in self.index_map.items()}

    def calculate_frame_error(self, user_frame, model_frame, joint_thresholds, default_threshold):
        p_user = np.array(user_frame)
        p_model = np.array(model_frame)
        
        # 1. Calculate Euclidean distance for each joint difference
        diff = p_user - p_model
        dists = np.sqrt(np.sum(diff**2, axis=1)) # Array of 13 elements
        
        total_error = np.sum(dists)
        bad_joints = []

        # 2. Check each joint against threshold
        for i, dist in enumerate(dists):
            threshold = joint_thresholds.get(i, default_threshold)
            
            if dist > threshold:
                joint_name = self.index_map.get(i if isinstance(i, int) else str(i), f"unknown_{i}")
                # Handle string keys in map just in case
                if joint_name == f"unknown_{i}" and str(i) in self.index_map:
                    joint_name = self.index_map[str(i)]
                    
                bad_joints.append({
                    "name": joint_name,
                    "index": i,
                    "error": float(dist),
                    "threshold": threshold
                })
                
        return total_error, bad_joints

    def calculate_grading(self, user_frame, model_frame, rules):
        """
        Calculates score and feedback based on rules.
        """
        p_user = np.array(user_frame)
        p_model = np.array(model_frame)
        
        current_score = rules.get("total_point", 100)
        feedback = []
        
        # Iterate over defined rule errors
        for error_rule in rules.get("errors", []):
            joint_name = error_rule["joint"]
            if joint_name not in self.name_to_index:
                continue
                
            idx = self.name_to_index[joint_name]
            
            # Ensure index is within bounds of user/model frames
            if idx >= len(p_user) or idx >= len(p_model):
                continue
                
            # user - model
            diff_vec = p_user[idx] - p_model[idx]
            
            # Check axes
            axis_map = {'x': 0, 'y': 1, 'z': 2}
            dist_rules = error_rule.get("distance", {})
            
            for axis_name, axis_idx in axis_map.items():
                val = diff_vec[axis_idx]
                axis_config = dist_rules.get(axis_name)
                if not axis_config:
                    continue
                
                rule_to_apply = None
                if val > 0:
                    rule_to_apply = axis_config.get("positive")
                elif val < 0:
                    rule_to_apply = axis_config.get("negative")
                    
                if rule_to_apply:
                    threshold = rule_to_apply.get("threshold", 0)
                    if abs(val) > threshold:
                        penalty = rule_to_apply.get("penalty_point", 0)
                        msg = rule_to_apply.get("message", "")
                        
                        current_score -= penalty
                        if msg:
                            feedback.append(msg)
                            
        return max(0, current_score), feedback
