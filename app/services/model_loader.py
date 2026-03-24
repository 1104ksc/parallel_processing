import time
from functools import lru_cache


class DummySequenceModel:
    def predict(self, sequence: str):
        time.sleep(2)  # 벤치마크용 처리 시간 시뮬레이션

        seq_len = len(sequence)

        if seq_len % 2 == 0:
            prediction = "high"
            score = min(0.95, 0.5 + (seq_len % 10) * 0.03)
        else:
            prediction = "low"
            score = max(0.05, 0.5 - (seq_len % 10) * 0.03)

        return {
            "prediction": prediction,
            "score": round(score, 4)
        }


@lru_cache(maxsize=1)
def load_model():
    return DummySequenceModel()