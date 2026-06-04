#!/bin/bash
# scripts/setup.sh
# One-time setup: install packages and copy data files
# Run: bash scripts/setup.sh

set -e

echo "=== Store Intelligence System — Setup ==="

# 1. Install Python packages
echo "[1/4] Installing Python packages..."
pip install -r requirements.txt --break-system-packages -q

# 2. Create data directories
echo "[2/4] Creating data directories..."
mkdir -p data/videos data/events data/sales

# 3. Copy data files (adjust paths as needed)
echo "[3/4] Copying data files..."
# Copy videos (update source path if different)
VIDEO_SRC="/mnt/user-data/uploads"

for i in 1 2 3 4 5; do
    if [ -f "$VIDEO_SRC/CAM_${i}.mp4" ]; then
        cp "$VIDEO_SRC/CAM_${i}.mp4" data/videos/
        echo "  ✓ CAM_${i}.mp4 copied"
    else
        echo "  ✗ CAM_${i}.mp4 not found at $VIDEO_SRC"
    fi
done

# Copy sales CSV
SALES_SRC="$VIDEO_SRC/Brigade_Bangalore_10_April_26__1_bc6219c.csv"
if [ -f "$SALES_SRC" ]; then
    cp "$SALES_SRC" data/sales/Brigade_Bangalore_10_April_26.csv
    echo "  ✓ Sales CSV copied"
fi

# 4. Download YOLOv8 model (will auto-download on first run too)
echo "[4/4] Pre-downloading YOLOv8 model..."
python3 -c "from ultralytics import YOLO; YOLO('yolov8n.pt')" 2>/dev/null && echo "  ✓ Model ready"

echo ""
echo "=== Setup complete! ==="
echo ""
echo "To run the full pipeline:"
echo "  python pipeline/run_pipeline.py"
echo ""
echo "To start the API:"
echo "  uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload"
echo ""
echo "To start the dashboard:"
echo "  streamlit run dashboard/app.py"
echo ""
echo "Or run everything with Docker:"
echo "  docker compose up"
