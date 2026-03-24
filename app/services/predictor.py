from app.services.model_loader import load_model


def predict_sequence(sequence: str) -> dict:
    model = load_model()

    # 테스트용: 특정 문자열 포함 시 강제 실패
    if "XXX" in sequence:
        raise ValueError("Invalid sequence: contains XXX")

    result = model.predict(sequence)

    return {
        "prediction": result["prediction"],
        "score": result["score"]
    }