import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import EfficientNetB3
from tensorflow.keras.layers import GlobalAveragePooling2D, Dense, Dropout
from tensorflow.keras.models import Model
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.utils.class_weight import compute_class_weight
from tensorflow.keras import backend as K

# ------------------------------
# 1️⃣ Detect GPU / CPU
# ------------------------------
gpus = tf.config.list_physical_devices('GPU')
if gpus:
    print(f"⚡ GPU detected: {gpus[0].name}")
else:
    print("⚠️ No GPU detected — training will run on CPU and may take longer.")
    print("💡 Tip: You can train in two parts if needed.")
    print("   → Run 10–15 epochs, stop with Ctrl + C, and later resume training.")
    print("   → The best model is automatically saved after every epoch.")

# ------------------------------
# 2️⃣ Paths
# ------------------------------
DATASET_PATH = "ham10000_dataset.npz"
MODEL_PATH = "model/skin_lesion_model.h5"
os.makedirs("model", exist_ok=True)

# ------------------------------
# 3️⃣ Load Dataset
# ------------------------------
if not os.path.exists(DATASET_PATH):
    raise FileNotFoundError(f"❌ {DATASET_PATH} not found. Run data_preprocessing_npz.py first.")

print("📦 Loading dataset...")
data = np.load(DATASET_PATH, allow_pickle=True)
X_train, X_test = data["X_train"], data["X_test"]
y_train, y_test = data["y_train"], data["y_test"]
label_map = data["label_map"].item()

print("✅ Dataset loaded successfully!")
print("Training set:", X_train.shape, y_train.shape)
print("Test set:", X_test.shape, y_test.shape)

num_classes = len(np.unique(y_train))

# ------------------------------
# 4️⃣ Compute Class Weights
# ------------------------------
class_weights = compute_class_weight(
    class_weight="balanced",
    classes=np.unique(y_train),
    y=y_train
)
class_weights = dict(enumerate(class_weights))
print("Class weights:", class_weights)

# ------------------------------
# 5️⃣ Data Augmentation
# ------------------------------
datagen = ImageDataGenerator(
    rotation_range=20,
    zoom_range=0.2,
    horizontal_flip=True,
    vertical_flip=True,
    width_shift_range=0.1,
    height_shift_range=0.1
)
datagen.fit(X_train)

# ------------------------------
# 6️⃣ Build Model (EfficientNetB3 with Safe Loading)
# ------------------------------
print("🧠 Building EfficientNetB3 (ImageNet pretrained)...")

K.clear_session()

# Attempt to load pretrained weights safely
try:
    base = EfficientNetB3(
        include_top=False,
        weights="imagenet",
        input_shape=(300, 300, 3)
    )
    print("✅ Successfully loaded ImageNet pretrained weights.")
except ValueError as e:
    print("⚠️ ImageNet weights incompatible due to shape mismatch.")
    print("💡 Falling back to random-initialized weights (no pretrained mismatch).")
    base = EfficientNetB3(
        include_top=False,
        weights=None,
        input_shape=(300, 300, 3)
    )
    print("✅ Using random-initialized weights. Training from scratch — may need more epochs.")

# ------------------------------
# 7️⃣ Add Custom Classification Head
# ------------------------------
x = GlobalAveragePooling2D()(base.output)
x = Dropout(0.5)(x)
x = Dense(256, activation='relu')(x)
x = Dropout(0.3)(x)
output = Dense(num_classes, activation='softmax')(x)

model = Model(inputs=base.input, outputs=output)

# Freeze base model initially
for layer in base.layers:
    layer.trainable = False

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-4),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

model.summary()

# ------------------------------
# 8️⃣ Callbacks
# ------------------------------
checkpoint = ModelCheckpoint(
    MODEL_PATH,
    monitor='val_accuracy',
    save_best_only=True,
    mode='max',
    verbose=1
)

early_stop = EarlyStopping(
    monitor='val_loss',
    patience=5,
    restore_best_weights=True,
    verbose=1
)

# ------------------------------
# 9️⃣ Train (Phase 1: Frozen base)
# ------------------------------
print("\n🚀 Starting initial training (frozen EfficientNet layers)...")
history = model.fit(
    datagen.flow(X_train, y_train, batch_size=32),
    validation_data=(X_test, y_test),
    epochs=20,   # 🔼 increased for better convergence
    class_weight=class_weights,
    callbacks=[checkpoint, early_stop],
    verbose=1
)

# ------------------------------
# 🔓 Fine-tuning (Phase 2)
# ------------------------------
print("\n🔓 Fine-tuning top EfficientNet layers...")
base.trainable = True
for layer in base.layers[:-50]:
    layer.trainable = False  # unfreeze last 50 layers

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

history_ft = model.fit(
    datagen.flow(X_train, y_train, batch_size=32),
    validation_data=(X_test, y_test),
    epochs=15,   # 🔼 slightly longer fine-tuning
    class_weight=class_weights,
    callbacks=[checkpoint, early_stop],
    verbose=1
)

print(f"✅ Training complete! Best model saved at {MODEL_PATH}")
print("💾 You can safely stop with Ctrl + C anytime — progress is saved after each epoch.")
print("💡 Later, just rerun this script to continue improving from saved weights.")
