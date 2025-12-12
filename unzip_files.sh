#!/bin/bash

# ---- CONFIGURE THESE ----
SOURCE_DIR="/Users/xiajie/Downloads/dha_fall_2025"        # folder containing zip files
DATA_TYPE=("rosbags" "gopro" "webcam") # the type of data to unzip       # folder to unzip into
# --------------------------
GOPRO_EXCLUDE_EXTS=("THM" "thm" "LRV" "lrv")


for data_type in "${DATA_TYPE[@]}"; do
    if [ ! -d "$SOURCE_DIR"/"$data_type" ]; then
        echo "Folder $SOURCE_DIR/$data_type not found."
        continue
    fi
    
    if [ ! -d "$SOURCE_DIR"/"$data_type"/processed ]; then
        mkdir -p "$SOURCE_DIR"/"$data_type"/processed
    fi

    # Loop through all .zip files in the source directory
    for zipfile in "$SOURCE_DIR"/"$data_type"/*.zip; do
        # Skip if no .zip files exist
        [ -e "$zipfile" ] || { echo "No zip files found."; exit 0; }
        DEST_DIR="$SOURCE_DIR"/"$data_type"/"$(basename "$zipfile" .zip)"
        if [ ! -d "$DEST_DIR" ]; then
            mkdir -p "$DEST_DIR"
        fi
        echo "Unzipping: $zipfile into $DEST_DIR"
        unzip -o "$zipfile" -d "$DEST_DIR"
        mv "$zipfile" "$SOURCE_DIR"/"$data_type"/processed
    done

done

# Process GoPro files by moving all files with excluded extensions to a new folder
for sub in "$SOURCE_DIR"/"gopro"/*/; do
    echo "Processing GoPro folder: $sub"
    [ -d "$sub" ] || continue

    if [ ! -d "$sub"/other_formats ]; then
        mkdir -p "$sub"/other_formats
    fi

    for ext in "${GOPRO_EXCLUDE_EXTS[@]}"; do
        find "$sub" -type f -name "*."$ext -exec mv {} "$sub"/other_formats \;
    done
done
echo "Done!"
