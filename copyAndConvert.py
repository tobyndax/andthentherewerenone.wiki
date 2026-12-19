import os
import shutil
import re
import argparse
from pathlib import Path

def _copy_and_update_file(source_path, relative_path, output_folder, output_images_folder, input_folder):
    parts = {part.lower() for part in Path(relative_path).parts}
    if "images" in parts:
        destination_path = os.path.join(output_images_folder, os.path.basename(source_path))
    else:
        destination_path = os.path.join(output_folder, os.path.basename(source_path))

    os.makedirs(os.path.dirname(destination_path), exist_ok=True)
    shutil.copy2(source_path, destination_path)

    if source_path.endswith(".md"):
        update_image_links(destination_path, relative_path, input_folder)


def process_wiki_folder(input_folder, output_folder):
    """Processes wiki, flattening Public and updating image links."""

    public_folder = os.path.join(input_folder, "Public")
    output_images_folder = os.path.join(output_folder, "images")
    os.makedirs(output_images_folder, exist_ok=True)

    if not os.path.exists(public_folder):
        print(f"Error: Public folder not found in {input_folder}")
        return

    for root, dirs, files in os.walk(public_folder):
        for file in files:
            source_path = os.path.join(root, file)
            relative_path = os.path.relpath(source_path, public_folder)

            parts = {part.lower() for part in Path(relative_path).parts}
            if "images" in parts:
                destination_path = os.path.join(output_images_folder, file)
            else:
                destination_path = os.path.join(output_folder, file)

            os.makedirs(os.path.dirname(destination_path), exist_ok=True)
            shutil.copy2(source_path, destination_path)

            if file.endswith(".md"):
                update_image_links(destination_path, relative_path, input_folder)

def update_image_links(file_path, relative_path_from_public, input_folder):
    """Updates image links in markdown, handling missing images."""

    with open(file_path, "r") as f:
        content = f.read()

    image_pattern = r"!\[\[([^\]\|]+)(\|[^\]]*)?\]\]"

    def replace_image_link(match):
        image_name = match.group(1)

        # Check in Images relative to the file, and also the main Images folder
        image_source_paths = [
            os.path.join(input_folder, "Public", os.path.dirname(relative_path_from_public), "Images", image_name), # Relative to file
            os.path.join(input_folder, "Public", "Images", image_name), # Main images folder
        ]

        image_exists = False
        for image_path in image_source_paths:
            if os.path.exists(image_path):
                image_exists = True
                break

        if image_exists:
            return f"![images/{image_name}](images/{image_name})"
        else:
            print(f"Warning: Image '{image_name}' not found. Link not updated in {file_path}")
            return match.group(0)

    updated_content = re.sub(image_pattern, replace_image_link, content)

    with open(file_path, "w") as f:
        f.write(updated_content)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Process a wiki folder, flattening the 'Public' directory and updating image links.")
    parser.add_argument("input_folder", help="The path to the input folder.")
    parser.add_argument("output_folder", help="The path to the output folder.")

    args = parser.parse_args()

    input_folder = args.input_folder
    output_folder = args.output_folder

    if not os.path.exists(input_folder):
        print(f"Error: Input folder '{input_folder}' not found.")
    elif os.path.exists(output_folder) and any(os.scandir(output_folder)):  # Check if output folder is empty
        overwrite = input(f"Warning: Output folder '{output_folder}' is not empty. Overwrite? (y/n): ")
        if overwrite.lower() != 'y':
            print("Processing cancelled.")
            exit()
    
    process_wiki_folder(input_folder, output_folder)
    print("Wiki folder processed successfully.")


