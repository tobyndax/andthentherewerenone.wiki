#!/bin/bash

# Ensure the 'images' directory exists
mkdir -p images

# Find all .md files in the current directory
find . -maxdepth 1 -name "*.md" -print0 | while IFS= read -r -d $'\0' file; do
  echo "Processing file: $file"

  # Use sed to perform the replacement, adding "images/"
  sed -i 's/!\[\[\([^]]*\)\]\]/\[\[images\/\1\]\]/g' "$file"

  if [[ $? -eq 0 ]]; then
    echo "Replacements done in $file"
  else
    echo "Error occurred while processing $file"
  fi
done

echo "Finished processing all .md files."
