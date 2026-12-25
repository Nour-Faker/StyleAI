"""Recognizes a garment from a photo with FashionCLIP (zero-shot, runs locally)."""

import logging
import threading
from dataclasses import dataclass

from PIL import Image

from app.core.catalog import CATEGORIES, STYLE_TAGS

logger = logging.getLogger(__name__)

MODEL_NAME = "patrickjohncyh/fashion-clip"


class TaggerUnavailable(Exception):
    """The model could not be loaded."""


@dataclass(frozen=True)
class Tags:
    category: str
    confidence: float
    style_tags: list[str]


class FashionTagger:
    def __init__(self):
        self._lock = threading.Lock()
        self._model = None
        self._processor = None
        self._category_features = None
        self._style_features = None

    @property
    def loaded(self) -> bool:
        return self._style_features is not None

    def load(self) -> None:
        """Load the model once. Downloads about 600 MB the first time."""
        with self._lock:
            if self.loaded:
                return
            try:
                # Imported here because torch takes seconds to import
                from transformers import CLIPModel, CLIPProcessor

                logger.info("Loading FashionCLIP...")
                self._model = CLIPModel.from_pretrained(MODEL_NAME).eval()
                self._processor = CLIPProcessor.from_pretrained(MODEL_NAME)
                self._category_features = self._encode_text(
                    [f"a photo of a {name}" for name in CATEGORIES]
                )
                self._style_features = self._encode_text(
                    [f"a photo of {tag} style clothing" for tag in STYLE_TAGS]
                )
                logger.info("FashionCLIP ready")
            except Exception as error:
                raise TaggerUnavailable(str(error)) from error

    def tag(self, image: Image.Image) -> Tags:
        self.load()
        features = self._encode_image(image)
        categories = self._probabilities(features, self._category_features)
        styles = self._probabilities(features, self._style_features)

        best = max(range(len(categories)), key=categories.__getitem__)
        top_styles = sorted(range(len(styles)), key=styles.__getitem__, reverse=True)[:2]
        return Tags(
            category=list(CATEGORIES)[best],
            confidence=categories[best],
            style_tags=[STYLE_TAGS[i] for i in top_styles],
        )

    def _encode_text(self, prompts: list[str]):
        import torch

        inputs = self._processor(text=prompts, return_tensors="pt", padding=True)
        with torch.no_grad():
            pooled = self._model.text_model(**inputs).pooler_output
            return torch.nn.functional.normalize(self._model.text_projection(pooled), dim=-1)

    def _encode_image(self, image: Image.Image):
        import torch

        inputs = self._processor(images=image, return_tensors="pt")
        with torch.no_grad():
            pooled = self._model.vision_model(**inputs).pooler_output
            return torch.nn.functional.normalize(self._model.visual_projection(pooled), dim=-1)

    def _probabilities(self, image_features, text_features) -> list[float]:
        # CLIP's learned scale turns raw similarities into meaningful probabilities
        logits = self._model.logit_scale.exp() * image_features @ text_features.T
        return logits[0].softmax(dim=0).tolist()


fashion_tagger = FashionTagger()
