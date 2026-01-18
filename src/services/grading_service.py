import json
from pathlib import Path
from services.grading_calculator import GradingCalculator

class GradingService:
    def __init__(self):
        
        try:
            root_dir = Path(__file__).parent.parent.parent
            config_path = root_dir / 'config' / 'index_map.json'
            
            if config_path.exists():
                with open(config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.index_map = data.get('index_map', data)
            else:
                self.index_map = None # Fallback to Calculator's default
        except Exception as e:
            print(f"[GradingService] Warning: Could not load index_map.json: {e}")
            self.index_map = None

        self.calculator = GradingCalculator(index_map=self.index_map)

    def evaluate_performance_detailed(self, user_sequence, model_sequence, mapping, rules):
        """
        Phiên bản nâng cấp: Trả về cả tổng lỗi và danh sách khớp sai chi tiết.
        """
        results = []
        
        n_frames = len(user_sequence)
        max_model_idx = len(model_sequence) - 1
        
        for i in range(n_frames):
            user_frame = user_sequence[i]
            
            # Lấy index từ mapping
            raw_model_idx = mapping[i]
            
            # Đảm bảo index không vượt quá giới hạn của mảng model
            if raw_model_idx > max_model_idx:
                model_idx = max_model_idx
            elif raw_model_idx < 0:
                model_idx = 0
            else:
                model_idx = raw_model_idx

            model_frame = model_sequence[model_idx]
            
            # Gọi hàm tính chi tiết từ calculator
            score, feedback = self.calculator.calculate_grading(
                user_frame, model_frame, rules
            )
            
            results.append({
                "frame_index": i,
                "mapped_model_frame": model_idx,
                "score": score,
                "feedback": feedback
            })
            
        return results