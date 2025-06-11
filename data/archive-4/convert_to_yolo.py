import os
import pandas as pd
from tqdm import tqdm

def convert_to_yolo(csv_path, output_dir):
    # Load CSV file
    df = pd.read_csv(csv_path)

    # Create output directories
    os.makedirs(output_dir, exist_ok=True)

    # Iterate through rows and convert to YOLO format
    for _, row in tqdm(df.iterrows(), total=len(df)):
        class_name = row['labels']
        filepath = row['filepaths']

        # Generate YOLO annotation
        annotation = f"{class_name} 0.5 0.5 1.0 1.0\n"  # Placeholder values

        # Write annotation to file
        image_name = os.path.basename(filepath)
        annotation_path = os.path.join(output_dir, f"{image_name.replace('.jpg', '.txt')}")
        with open(annotation_path, 'w') as f:
            f.write(annotation)

if __name__ == "__main__":
    csv_path = "car parts/car parts.csv"
    output_dir = "car parts/yolo_labels"
    convert_to_yolo(csv_path, output_dir)
