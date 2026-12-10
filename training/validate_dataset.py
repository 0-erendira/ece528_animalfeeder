from pathlib import Path
from collections import Counter
import hashlib
import math

ROOT = Path(__file__).resolve().parent.parent
DATASET = ROOT / "dataset"

SPLITS = ["train", "val", "test"]

CLASS_NAMES = {
    0: "turtle",
    1: "squirrel"
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

total_images = 0
total_objects = Counter()
errors = []
seen_hashes = {}

for split in SPLITS:

    images_path = DATASET / "images" / split
    labels_path = DATASET / "labels" / split

    images = [
        p for p in images_path.iterdir()
        if p.suffix.lower() in IMAGE_EXTENSIONS
    ]

    labels = list(labels_path.glob("*.txt"))

    image_names = {p.stem for p in images}
    label_names = {p.stem for p in labels}

    counts = Counter()

    print(f"\n{split.upper()}")
    print("Images:", len(images))
    print("Labels:", len(labels))

    # Check image-label correspondence
    for name in image_names - label_names:
        errors.append(f"{split}: Missing label: {name}")

    for name in label_names - image_names:
        errors.append(f"{split}: Missing image: {name}")

    # Check exact duplicate images
    for image in images:

        digest = hashlib.sha256(
            image.read_bytes()
        ).hexdigest()

        if digest in seen_hashes:
            errors.append(
                f"Duplicate: {image} and "
                f"{seen_hashes[digest]}"
            )
        else:
            seen_hashes[digest] = image

    # Validate annotation contents
    for label in labels:

        for line in label.read_text().splitlines():

            values = line.split()

            if not values:
                continue

            try:
                if len(values) != 5:
                    raise ValueError("Invalid format")

                class_id = int(values[0])

                if class_id not in CLASS_NAMES:
                    raise ValueError("Invalid class ID")

                xc, yc, w, h = map(float, values[1:])

                if not all(
                    math.isfinite(v) and 0 <= v <= 1
                    for v in [xc, yc, w, h]
                ):
                    raise ValueError("Invalid coordinates")

                if w <= 0 or h <= 0:
                    raise ValueError("Invalid box size")

                tolerance = 0.001

                if (
                    xc - w / 2 < -tolerance
                    or yc - h / 2 < -tolerance
                    or xc + w / 2 > 1 + tolerance
                    or yc + h / 2 > 1 + tolerance
                ):
                    raise ValueError("Box outside image")

                counts[class_id] += 1

            except ValueError as error:
                errors.append(f"{label}: {error}")

    total_images += len(images)
    total_objects.update(counts)

    for class_id, name in CLASS_NAMES.items():
        print(f"{name}: {counts[class_id]} objects")

print("\nFINAL DATASET SUMMARY")
print("=" * 40)

print("Total images:", total_images)

for class_id, name in CLASS_NAMES.items():
    print(f"{name}: {total_objects[class_id]} objects")

print("Total objects:", sum(total_objects.values()))
print("Validation errors:", len(errors))

if errors:
    for error in errors:
        print(error)

    raise SystemExit("DATASET VALIDATION FAILED")

else:
    print("DATASET VALIDATION PASSED")