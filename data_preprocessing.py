import os
import numpy as np
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from tensorflow.keras.utils import to_categorical
from PIL import Image
from tqdm import tqdm

class HAM10000Preprocessor:
    def __init__(self, dataset_dir="data", image_size=(224, 224)):
        self.dataset_dir = dataset_dir
        self.image_size = image_size
        self.metadata_path = os.path.join(dataset_dir, "HAM10000_metadata.csv")
        self.image_dir = os.path.join(dataset_dir, "images")
        self.image_dir_alt = os.path.join(dataset_dir, "HAM10000_images")

        self.images = []
        self.labels = []
        self.label_encoder = None

    def load_and_preprocess_data(self):
        """Load HAM10000 dataset images + metadata and preprocess them"""
        if not os.path.exists(self.metadata_path):
            raise FileNotFoundError(f"Metadata file not found at {self.metadata_path}")

        print("Loading metadata...")
        df = pd.read_csv(self.metadata_path)

        if "image_id" not in df.columns or "dx" not in df.columns:
            raise ValueError("Metadata CSV must contain 'image_id' and 'dx' columns.")

        print(f"Loading {len(df)} images...")

        for _, row in tqdm(df.iterrows(), total=len(df)):
            # Try both possible image folders
            img_path = os.path.join(self.image_dir, f"{row['image_id']}.jpg")
            if not os.path.exists(img_path):
                img_path = os.path.join(self.image_dir_alt, f"{row['image_id']}.jpg")

            if not os.path.exists(img_path):
                continue  # skip missing

            try:
                img = Image.open(img_path).convert("RGB")
                img = img.resize(self.image_size)
                img_array = np.array(img) / 255.0  # normalize
                self.images.append(img_array)
                self.labels.append(row["dx"])
            except Exception as e:
                print(f"Error loading {img_path}: {e}")
                continue

        self.images = np.array(self.images, dtype=np.float32)
        print(f"Loaded {len(self.images)} images")
        if len(self.images) > 0:
            print(f"Image shape: {self.images.shape}")
        else:
            print("⚠️ No images loaded!")

        # Encode labels
        self.label_encoder = LabelEncoder()
        self.labels = self.label_encoder.fit_transform(self.labels)
        self.labels = to_categorical(self.labels)

        # Print class distribution
        label_counts = pd.Series(
            self.label_encoder.inverse_transform(np.argmax(self.labels, axis=1))
        ).value_counts()
        for label, count in label_counts.items():
            print(f"{label}: {count} samples")

        return self.images, self.labels

    def split_and_save(self, test_size=0.2, random_state=42):
        """Split dataset into train/test and save as compressed .npz"""
        print("Splitting dataset...")
        X_train, X_test, y_train, y_test = train_test_split(
            self.images,
            self.labels,
            test_size=test_size,
            random_state=random_state,
            stratify=self.labels
        )

        print(f"Training set: {len(X_train)} samples")
        print(f"Test set: {len(X_test)} samples")

        # Ensure model directory exists
        os.makedirs("model", exist_ok=True)

        # Save as compressed .npz
        np.savez_compressed(
            "model/ham10000_dataset.npz",
            X_train=X_train,
            X_test=X_test,
            y_train=y_train,
            y_test=y_test
        )
        print("✅ Saved compressed dataset to model/ham10000_dataset.npz")

        return X_train, X_test, y_train, y_test


def main():
    preprocessor = HAM10000Preprocessor()
    X, y = preprocessor.load_and_preprocess_data()
    if len(X) == 0:
        print("❌ No images were loaded. Please check your dataset paths.")
        return
    preprocessor.split_and_save()


if __name__ == "__main__":
    main()
