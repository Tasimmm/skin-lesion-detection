import os
import numpy as np
import pandas as pd
import cv2
from sklearn.model_selection import train_test_split
from tqdm import tqdm

# Paths
IMAGE_DIR = "data/HAM10000_images"
META_PATH = "data/HAM10000_metadata.csv"
OUTPUT_PATH = "ham10000_dataset.npz"

IMG_SIZE = (300, 300)

print("Loading metadata...")
df = pd.read_csv(META_PATH)

label_map = {label: i for i, label in enumerate(df["dx"].unique())}
print("Label map:", label_map)

n_samples = len(df)
print(f"Preparing to load {n_samples} images...")

# Create empty arrays using memmap (saves RAM)
X_memmap = np.memmap("X_temp.dat", dtype="float32", mode="w+", shape=(n_samples, IMG_SIZE[0], IMG_SIZE[1], 3))
y_memmap = np.memmap("y_temp.dat", dtype="int32", mode="w+", shape=(n_samples,))

# Load images one by one into memmap
for i, row in tqdm(df.iterrows(), total=n_samples):
    img_path = os.path.join(IMAGE_DIR, row["image_id"] + ".jpg")
    img = cv2.imread(img_path, cv2.IMREAD_COLOR)  # always 3 channels
    if img is None:
        continue
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, IMG_SIZE)
    X_memmap[i] = img.astype("float32") / 255.0
    y_memmap[i] = label_map[row["dx"]]

# Convert back to numpy (small copy now)
X = np.array(X_memmap)
y = np.array(y_memmap)

print("Loaded:", X.shape, y.shape)

# Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print("Training set:", X_train.shape, y_train.shape)
print("Test set:", X_test.shape, y_test.shape)

# Save to compressed NPZ
np.savez_compressed(
    OUTPUT_PATH,
    X_train=X_train, X_test=X_test,
    y_train=y_train, y_test=y_test,
    label_map=label_map
)

print(f"✅ Dataset saved to {OUTPUT_PATH}")

# Cleanup temporary files
os.remove("X_temp.dat")
os.remove("y_temp.dat")
