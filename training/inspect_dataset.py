from pathlib import Path
from collections import Counter
import yaml

# Locate the project directory
ROOT = Path(__file__).resolve().parent.parent

RAW_DATASETS = ROOT / "raw_datasets"

SPLITS = ["train", "valid", "test"]


def inspect_dataset(animal):

    dataset_path = RAW_DATASETS / animal

    # Read original dataset configuration
    with open(dataset_path / "data.yaml", "r") as file:
        config = yaml.safe_load(file)

    class_names = config["names"]

    total_objects = Counter()

    print(f"\n{'=' * 40}")
    print(f"Dataset: {animal}")
    print(f"{'=' * 40}")

    for split in SPLITS:

        labels_path = dataset_path / split / "labels"

        class_counts = Counter()

        for label_file in labels_path.glob("*.txt"):

            with open(label_file, "r") as file:

                for line in file:

                    values = line.strip().split()

                    if not values:
                        continue

                    class_id = int(values[0])

                    class_counts[class_id] += 1

        total_objects.update(class_counts)

        print(f"\n{split.upper()}")

        for class_id, count in sorted(class_counts.items()):

            print(
                f"Class {class_id} "
                f"({class_names[class_id]}): {count}"
            )

    print("\nTOTAL ANNOTATED OBJECTS")

    for class_id, count in sorted(total_objects.items()):

        print(
            f"Class {class_id} "
            f"({class_names[class_id]}): {count}"
        )

    print("Total objects:", sum(total_objects.values()))


inspect_dataset("turtle")
inspect_dataset("squirrel")