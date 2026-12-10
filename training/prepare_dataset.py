from pathlib import Path
from collections import Counter
import shutil
import hashlib
import math
import cv2

# Project paths
ROOT = Path(__file__).resolve().parent.parent

RAW = ROOT / "raw_datasets"
OUTPUT = ROOT / "dataset"

# New class IDs and number of original classes
DATASETS = {
    "turtle": (0, 7),
    "squirrel": (1, 5)
}

# Process evaluation images first so exact
# duplicates cannot leak into training.
SPLITS = {
    "test": "test",
    "valid": "val",
    "train": "train"
}

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}

seen_hashes = set()
stats = Counter()
object_counts = Counter()


def image_hash(image_path):
    return hashlib.sha256(
        image_path.read_bytes()
    ).hexdigest()


def remap_labels(label_path, new_class, num_classes):

    new_lines = []

    for line in label_path.read_text().splitlines():

        values = line.split()

        if not values:
            continue

        if len(values) != 5:
            raise ValueError("Invalid annotation format")

        old_class = int(values[0])

        if not 0 <= old_class < num_classes:
            raise ValueError("Invalid original class ID")

        xc, yc, w, h = map(float, values[1:])

        coordinates = [xc, yc, w, h]

        if not all(math.isfinite(v) for v in coordinates):
            raise ValueError("Non-finite coordinates")

        if not all(0 <= v <= 1 for v in coordinates):
            raise ValueError("Coordinates outside 0-1")

        if w <= 0 or h <= 0:
            raise ValueError("Invalid bounding box size")

        # Check bounding box boundaries.
        # Small tolerance allows rounding differences.
        tolerance = 0.001

        if (
            xc - w / 2 < -tolerance
            or yc - h / 2 < -tolerance
            or xc + w / 2 > 1 + tolerance
            or yc + h / 2 > 1 + tolerance
        ):
            raise ValueError("Bounding box outside image")

        # Change class ID but preserve coordinates
        new_line = f"{new_class} " + " ".join(values[1:])

        new_lines.append(new_line)

    return new_lines


def prepare_split(animal, source_split, target_split):

    new_class, num_classes = DATASETS[animal]

    source_images = RAW / animal / source_split / "images"
    source_labels = RAW / animal / source_split / "labels"

    target_images = OUTPUT / "images" / target_split
    target_labels = OUTPUT / "labels" / target_split

    target_images.mkdir(parents=True, exist_ok=True)
    target_labels.mkdir(parents=True, exist_ok=True)

    for image_path in sorted(source_images.iterdir()):

        if image_path.suffix.lower() not in IMAGE_EXTENSIONS:
            continue

        label_path = source_labels / (
            image_path.stem + ".txt"
        )

        if not label_path.exists():
            stats["missing_labels"] += 1
            print("Missing label:", image_path)
            continue

        # Verify that the image can be decoded
        image = cv2.imread(str(image_path))

        if image is None:
            stats["invalid_images"] += 1
            continue

        # Check and convert annotations
        try:
            new_labels = remap_labels(
                label_path,
                new_class,
                num_classes
            )

        except ValueError as error:
            stats["invalid_labels"] += 1
            print(label_path.name, "-", error)
            continue

        # Check for exact duplicate images
        digest = image_hash(image_path)

        if digest in seen_hashes:
            stats["duplicates"] += 1
            continue

        # Create unique filenames
        new_name = f"{animal}_{image_path.stem}"

        destination_image = target_images / (
            new_name + image_path.suffix
        )

        destination_label = target_labels / (
            new_name + ".txt"
        )

        if destination_image.exists() or destination_label.exists():
            raise FileExistsError(new_name)

        # Copy image and write converted annotation
        shutil.copy2(image_path, destination_image)

        destination_label.write_text(
            "\n".join(new_labels)
        )

        seen_hashes.add(digest)

        stats["copied"] += 1
        stats[f"{animal}_{target_split}"] += 1

        object_counts[animal] += len(new_labels)


def main():

    # Avoid mixing new results with an earlier run
    if OUTPUT.exists() and any(
        p.is_file() for p in OUTPUT.rglob("*")
    ):
        exit("Dataset folder is not empty. Check it first.")

    for source_split, target_split in SPLITS.items():

        for animal in DATASETS:

            print(
                f"Processing {animal}: "
                f"{source_split} -> {target_split}"
            )

            prepare_split(
                animal,
                source_split,
                target_split
            )

    print("\nDATASET PREPARATION COMPLETE")
    print("=" * 40)

    for name, count in sorted(stats.items()):
        print(f"{name}: {count}")

    print("\nANNOTATED OBJECTS")

    for animal, count in object_counts.items():
        print(f"{animal}: {count}")


if __name__ == "__main__":
    main()