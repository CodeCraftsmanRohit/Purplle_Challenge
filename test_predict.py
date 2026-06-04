import sys
from pathlib import Path
import pandas as pd
import json
import traceback

sys.path.append(str(Path("d:/purple-feat-all-improvements/purple-feat-all-improvements")))

from pipeline.metrics_engine import load_sales, load_events
from pipeline.predictive import get_all_predictions

try:
    events = load_events()
    sales = load_sales()
    preds = get_all_predictions(events, sales)
    print("Predictions:", preds)
except Exception as e:
    traceback.print_exc()
