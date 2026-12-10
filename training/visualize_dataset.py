from pathlib import Path
import random
import cv2
import yaml

ROOT = Path(__file__).resolve().parent.parent

DATASET = ROOT / "raw_datasets" / "squirrel"

# Original class to inspect
TARGET_CLASS = 4

# Number of sample images
SAMPLE_COUNT = 15

SPLITS = ["train", "valid", "test"]

# Load class names
with open(DATASET / "data.yaml", "r") as file:
    config = yaml.safe_load(file)

class_names = config["names"]

samples = []

# Find images containing the selected class
for split in SPLITS:

    images_path = DATASET / split / "images"
    labels_path = DATASET / split / "labels"

    for image_path in images_path.iterdir():

        if image_path.suffix.lower() not in [
            ".jpg", ".jpeg", ".png"
        ]:
            continue

        label_path = labels_path / (
            image_path.stem + ".txt"
        )

        if not label_path.exists():
            continue

        lines = label_path.read_text().splitlines()

        for line in lines:

            values = line.split()

            if len(values) != 5:
                continue

            class_id = int(values[0])

            if class_id == TARGET_CLASS:

                samples.append(
                    (image_path, label_path)
                )

                break

print("Selected class:", TARGET_CLASS)
print("Class name:", class_names[TARGET_CLASS])
print("Matching images:", len(samples))

# Randomly select images
random.seed(42)
random.shuffle(samples)

samples = samples[:SAMPLE_COUNT]

# Display the selected images
for index, (image_path, label_path) in enumerate(samples):

    image = cv2.imread(str(image_path))

    if image is None:
        continue

    height, width = image.shape[:2]

    for line in label_path.read_text().splitlines():

        values = line.split()

        if len(values) != 5:
            continue

        class_id = int(values[0])

        xc, yc, bw, bh = map(float, values[1:])

        # Convert normalized coordinates to pixels
        x1 = int((xc - bw / 2) * width)
        y1 = int((yc - bh / 2) * height)

        x2 = int((xc + bw / 2) * width)
        y2 = int((yc + bh / 2) * height)

        # Highlight the class we are inspecting
        color = (
            (0, 255, 0)
            if class_id == TARGET_CLASS
            else (0, 165, 255)
        )

        cv2.rectangle(
            image,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        label = f"{class_id}: {class_names[class_id]}"

        cv2.putText(
            image,
            label,
            (x1, max(20, y1 - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2
        )

    print(f"\nImage {index + 1}/{len(samples)}")
    print(image_path.name)

    cv2.imshow("Dataset Inspection", image)

    key = cv2.waitKey(0) & 0xFF

    if key == ord("q"):
        break

cv2.destroyAllWindows()