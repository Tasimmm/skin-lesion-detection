import tensorflow as tf
import numpy as np

print("📦 Loading dataset...")
data = np.load("ham10000_dataset.npz", allow_pickle=True)

print("🧠 Loading trained model...")
model = tf.keras.models.load_model("model/skin_lesion_model.h5")

print("🧪 Evaluating model on test set...")
loss, acc = model.evaluate(data["X_test"], data["y_test"], verbose=1)

print("\n✅ Model Evaluation Complete!")
print(f"📊 Test Accuracy: {acc*100:.2f}%")
print(f"📉 Test Loss: {loss:.4f}")
