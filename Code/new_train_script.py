import random
import json
import pickle
import numpy as np
import tensorflow as tf
import nltk
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

# NLTK downloads
for package in ['punkt', 'wordnet', 'omw-1.4']:
    nltk.download(package, quiet=True)

# Initialize
lemmatizer = WordNetLemmatizer()

# Load intents
try:
    with open('intent.json', encoding='utf-8') as f:
        intents = json.load(f)
except FileNotFoundError:
    print("❌ Error: intent.json not found!")
    exit(1)

# Data preprocessing
words = []
classes = []
documents = []
ignore_letters = ['?', '!', '.', ',', '/']

print("📚 Processing intents...")
for intent in intents['intents']:
    for example in intent['examples']:
        word_list = word_tokenize(example)
        words.extend(word_list)
        documents.append((word_list, intent['name']))
        if intent['name'] not in classes:
            classes.append(intent['name'])

# Clean and sort
words = [lemmatizer.lemmatize(w.lower()) for w in words if w not in ignore_letters]
words = sorted(set(words))
classes = sorted(set(classes))

# Save preprocessed data
pickle.dump(words, open('words.pkl', 'wb'))
pickle.dump(classes, open('classes.pkl', 'wb'))
print(f"📊 Vocabulary: {len(words)} words, {len(classes)} intents")

# Prepare training data
print("🔨 Building training data...")
training = []
output_empty = [0] * len(classes)

for document in documents:
    # Optimized bag-of-words creation
    word_patterns = [lemmatizer.lemmatize(w.lower()) for w in document[0]]
    word_set = set(word_patterns)
    bag = [1 if word in word_set else 0 for word in words]
    
    output_row = list(output_empty)
    output_row[classes.index(document[1])] = 1
    training.append(bag + output_row)

random.shuffle(training)
training = np.array(training, dtype=np.float32)

train_x = training[:, :len(words)]
train_y = training[:, len(words):]

print(f"✅ Training data prepared: {len(train_x)} samples")

# Build model
print("🏗️  Building neural network...")
model = tf.keras.Sequential([
    tf.keras.layers.Dense(128, input_shape=(len(train_x[0]),), activation='relu'),
    tf.keras.layers.Dropout(0.5),
    tf.keras.layers.Dense(64, activation='relu'),
    tf.keras.layers.Dropout(0.3),
    tf.keras.layers.Dense(len(train_y[0]), activation='softmax')
])

# Compile
model.compile(
    loss='categorical_crossentropy',
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    metrics=['accuracy']
)

# Callbacks
early_stop = tf.keras.callbacks.EarlyStopping(
    monitor='val_loss',
    patience=25,
    restore_best_weights=True,
    verbose=1
)

reduce_lr = tf.keras.callbacks.ReduceLROnPlateau(
    monitor='val_loss',
    factor=0.5,
    patience=10,
    min_lr=0.00001,
    verbose=1
)

# Train
print("🚀 Training model...")
hist = model.fit(
    train_x, train_y,
    epochs=200,
    batch_size=8,
    verbose=1,
    callbacks=[early_stop, reduce_lr],
    validation_split=0.15
)

# Save model
model.save('chat_bearcats_model.h5')
print("\n✅ Model trained and saved successfully!")
print(f"📈 Final accuracy: {hist.history['accuracy'][-1]:.4f}")
print(f"📉 Final loss: {hist.history['loss'][-1]:.4f}")