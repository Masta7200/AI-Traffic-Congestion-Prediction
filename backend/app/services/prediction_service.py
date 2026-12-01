"""Loads the trained model bundle exported by the notebook and runs predictions.

The notebook saves a joblib dict:
    {
        "model": sklearn Pipeline/estimator with predict_proba,
        "model_name": str,
        "feature_columns": list[str],
        "classes": list[str],
        "metrics": dict[str, float],
        "sklearn_version": str,
        "trained_at": str,
    }
"""

import logging
from functools import lru_cache

import joblib
import sklearn

from app.config import get_settings
from app.schemas.traffic import ModelInfo, PredictionRequest, PredictionResponse
from app.utils.preprocessing import build_features, single_input_to_raw

logger = logging.getLogger(__name__)


class ModelNotLoadedError(RuntimeError):
    pass


class PredictionService:
    def __init__(self) -> None:
        self.bundle: dict | None = None
        self.load()

    def load(self) -> None:
        path = get_settings().model_file
        if not path.exists():
            logger.warning("Model file not found at %s - /predict will return 503.", path)
            self.bundle = None
            return

        self.bundle = joblib.load(path)
        trained_with = self.bundle.get("sklearn_version")
        if trained_with and trained_with != sklearn.__version__:
            logger.warning(
                "Model trained with scikit-learn %s but running %s. "
                "Install the same version to avoid errors.",
                trained_with,
                sklearn.__version__,
            )
        logger.info("Loaded model '%s' from %s", self.bundle.get("model_name"), path)

    @property
    def is_loaded(self) -> bool:
        return self.bundle is not None

    def info(self) -> ModelInfo:
        if not self.bundle:
            return ModelInfo(loaded=False)
        return ModelInfo(
            loaded=True,
            model_name=self.bundle.get("model_name"),
            classes=[str(c) for c in self.bundle.get("classes", [])],
            feature_columns=self.bundle.get("feature_columns", []),
            metrics=self.bundle.get("metrics", {}),
            trained_at=self.bundle.get("trained_at"),
            sklearn_version=self.bundle.get("sklearn_version"),
        )

    def predict(self, req: PredictionRequest) -> PredictionResponse:
        if not self.bundle:
            raise ModelNotLoadedError(
                "Model not loaded. Train it in the notebook and copy "
                "traffic_model.joblib into the models/ folder."
            )

        model = self.bundle["model"]
        raw = single_input_to_raw(
            req.hour, req.minute, req.day_of_week,
            req.car_count, req.bike_count, req.bus_count, req.truck_count,
        )
        features = build_features(raw)[self.bundle["feature_columns"]]

        proba = model.predict_proba(features)[0]
        classes = [str(c) for c in model.classes_]
        probabilities = {c: round(float(p), 4) for c, p in zip(classes, proba)}
        best = max(probabilities, key=probabilities.get)

        return PredictionResponse(
            traffic_situation=best,
            confidence=probabilities[best],
            probabilities=probabilities,
            total_vehicles=int(features["Total"].iloc[0]),
            model_name=self.bundle.get("model_name", "unknown"),
        )


@lru_cache
def get_prediction_service() -> PredictionService:
    return PredictionService()
