import os
import numpy as np
import cv2
from tensorflow import keras
from tensorflow.keras.preprocessing import image
from PIL import Image

# -------------------------------
# Custom Exceptions
# -------------------------------
class NonLesionError(Exception):
    """Raised when uploaded image is not a skin lesion"""
    pass

# -------------------------------
# Lesion Gate (binary filter)
# -------------------------------
class LesionGate:
    def __init__(self, model_path='model/lesion_gate.h5', threshold=0.6):
        self.threshold = threshold
        if os.path.exists(model_path):
            self.gate_model = keras.models.load_model(model_path)
            print(f"✅ Lesion Gate loaded from {model_path}")
        else:
            self.gate_model = None
            print("⚠️ Lesion gate model not found. Skipping non-lesion detection.")

    def assert_is_lesion(self, image_input):
        if self.gate_model is None:
            return  # Skip check if no model

        # Load image (string path or array)
        if isinstance(image_input, str):
            img = cv2.imread(image_input)
            if img is None:
                raise NonLesionError("Invalid image file.")
            img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        elif isinstance(image_input, np.ndarray):
            img = image_input
        elif isinstance(image_input, Image.Image):
            img = np.array(image_input.convert("RGB"))
        else:
            raise NonLesionError("Unsupported image input type.")

        # Resize + normalize
        img = cv2.resize(img, (224, 224))
        img = img.astype("float32") / 255.0
        img = np.expand_dims(img, 0)

        # Predict
        prob = float(self.gate_model.predict(img, verbose=0)[0][0])
        if prob < self.threshold:
            raise NonLesionError(
                "❌ This image does not appear to be a skin lesion. "
                "Please upload a clear close-up photo of a lesion."
            )

# -------------------------------
# Skin Lesion Classifier
# -------------------------------
class SkinLesionPredictor:
    def __init__(self, model_path='model/skin_lesion_model.h5'):
        self.model_path = model_path
        self.model = None
        self.classes = ['nv', 'mel', 'bcc', 'akiec', 'bkl', 'df', 'vasc']
        self.class_names = {
            'nv': 'Melanocytic nevi',
            'mel': 'Melanoma',
            'bcc': 'Basal cell carcinoma',
            'akiec': 'Actinic keratoses',
            'bkl': 'Benign keratosis',
            'df': 'Dermatofibroma',
            'vasc': 'Vascular lesions'
        }
        self.severity_mapping = {
            'nv': 'low',
            'mel': 'high',
            'bcc': 'medium',
            'akiec': 'medium',
            'bkl': 'low',
            'df': 'low',
            'vasc': 'low'
        }
        self.load_model()
        # 🔹 Add Lesion Gate
        self.lesion_gate = LesionGate()

    def load_model(self):
        if os.path.exists(self.model_path):
            self.model = keras.models.load_model(self.model_path)
            print(f"✅ Classifier loaded from {self.model_path}")
        else:
            self.model = None
            print(f"⚠️ Model not found at {self.model_path}. Predictions disabled.")

    def preprocess_image(self, image_input):
        if isinstance(image_input, str):
            img = image.load_img(image_input, target_size=(224, 224))
        elif isinstance(image_input, Image.Image):
            img = image_input.resize((224, 224)).convert("RGB")
        else:
            raise ValueError("Unsupported image input type")

        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0) / 255.0
        return img_array

    def predict(self, image_input):
        if self.model is None:
            return None, None, None, None

        # 🔹 Run Lesion Gate first
        self.lesion_gate.assert_is_lesion(image_input)

        processed_image = self.preprocess_image(image_input)
        predictions = self.model.predict(processed_image, verbose=0)
        idx = np.argmax(predictions[0])
        confidence = float(predictions[0][idx])
        predicted_class = self.classes[idx]
        class_name = self.class_names[predicted_class]
        severity = self.severity_mapping[predicted_class]

        return predicted_class, class_name, confidence, severity

    def predict_with_all_probabilities(self, image_input):
        if self.model is None:
            return {}

        processed_image = self.preprocess_image(image_input)
        predictions = self.model.predict(processed_image, verbose=0)[0]
        return {
            self.class_names[self.classes[i]]: float(predictions[i])
            for i in range(len(self.classes))
        }

# -------------------------------
# Quick test
# -------------------------------
def test_predictor():
    predictor = SkinLesionPredictor()
    test_image = "data/HAM10000_images/ISIC_0024306.jpg"  # replace with a sample
    try:
        predicted_class, class_name, confidence, severity = predictor.predict(test_image)
        print(f"Prediction: {class_name} ({predicted_class})")
        print(f"Confidence: {confidence:.4f}, Severity: {severity}")
    except NonLesionError as e:
        print(str(e))


if __name__ == "__main__":
    test_predictor()
