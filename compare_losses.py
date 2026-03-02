import matplotlib.pyplot as plt


def load_losses_from_txt(filepath):
    losses = []
    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if line.startswith("test loss:"):
                value = float(line.split(":")[1])
                losses.append(value)
    return losses


# Load both loss files
original_losses = load_losses_from_txt("original_losses.txt")
generated_losses = load_losses_from_txt("generated_losses.txt")

print("Original epochs:", len(original_losses))
print("Generated epochs:", len(generated_losses))

# Plot Original
plt.figure()
plt.plot(original_losses)
plt.title("Original Dataset - Test Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.grid(True)  # <-- Added grid
plt.show()

# Plot Generated
plt.figure()
plt.plot(generated_losses)
plt.title("Generated Dataset - Test Loss")
plt.xlabel("Epoch")
plt.ylabel("Loss")
plt.grid(True)  # <-- Added grid
plt.show()


'''

import matplotlib.pyplot as plt


def load_losses_from_txt(filepath):
    losses = []
    with open(filepath, "r") as f:
        for line in f:
            line = line.strip()
            if line.startswith("test loss:"):
                value = float(line.split(":")[1])
                losses.append(value)
    return losses


# Load losses
original_losses = load_losses_from_txt("original_losses.txt")
generated_losses = load_losses_from_txt("generated_losses.txt")

print("Original epochs:", len(original_losses))
print("Generated epochs:", len(generated_losses))

epochs_original = range(1, len(original_losses) + 1)
epochs_generated = range(1, len(generated_losses) + 1)

# --------- Plot Both on Same Graph ---------
plt.figure(figsize=(10, 6))

plt.plot(epochs_original, original_losses, marker='o', label="Original Dataset")
plt.plot(epochs_generated, generated_losses, marker='s', label="Generated Dataset")

plt.title("Test Loss Comparison Across Epochs")
plt.xlabel("Epoch")
plt.ylabel("Test Loss")

plt.grid(True)
plt.legend()

plt.tight_layout()
plt.show()

'''