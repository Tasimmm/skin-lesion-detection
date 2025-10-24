import os
import tensorflow as tf
from tensorflow.keras import layers, models
from tensorflow.keras.applications import EfficientNetB0
from tensorflow.keras.preprocessing import image_dataset_from_directory

IMG_SIZE = (224, 224)
BATCH = 32
DATA_DIR = "data_gate"

# ✅ Load dataset as RGB
train_ds = image_dataset_from_directory(
    DATA_DIR,
    validation_split=0.2,
    subset="training",
    seed=42,
    image_size=IMG_SIZE,
    batch_size=BATCH,
    label_mode="binary",
    color_mode="rgb"   # force 3 channels
)
val_ds = image_dataset_from_directory(
    DATA_DIR,
    validation_split=0.2,
    subset="validation",
    seed=42,
    image_size=IMG_SIZE,
    batch_size=BATCH,
    label_mode="binary",
    color_mode="rgb"   # force 3 channels
)

AUTOTUNE = tf.data.AUTOTUNE
train_ds = train_ds.shuffle(1000).prefetch(AUTOTUNE)
val_ds = val_ds.prefetch(AUTOTUNE)

# ✅ Build EfficientNet-based model WITHOUT pretrained weights (fix shape mismatch)
base = EfficientNetB0(include_top=False, weights=None, input_shape=IMG_SIZE+(3,))
base.trainable = True  # train from scratch since no ImageNet weights

inp = layers.Input(shape=IMG_SIZE+(3,))
x = tf.keras.applications.efficientnet.preprocess_input(inp)
x = base(x, training=True)
x = layers.GlobalAveragePooling2D()(x)
x = layers.Dropout(0.2)(x)
out = layers.Dense(1, activation="sigmoid")(x)

model = models.Model(inp, out)
model.compile(
    optimizer="adam",
    loss="binary_crossentropy",
    metrics=[tf.keras.metrics.AUC(name="val_auc"), "accuracy"]
)

cb = [
    tf.keras.callbacks.ModelCheckpoint(
        "model/lesion_gate.h5",
        save_best_only=True,
        monitor="val_auc",
        mode="max"
    ),
    tf.keras.callbacks.EarlyStopping(
        patience=5,
        restore_best_weights=True,
        monitor="val_auc",
        mode="max"
    )
]

print("🚀 Starting Lesion Gate training...")
history = model.fit(train_ds, validation_data=val_ds, epochs=10, callbacks=cb)
print("✅ Saved gate to model/lesion_gate.h5")
