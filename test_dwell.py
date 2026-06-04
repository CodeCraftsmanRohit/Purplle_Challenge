import sys
import json
from pathlib import Path
sys.path.append(str(Path("d:/purple-feat-all-improvements/purple-feat-all-improvements")))
from pipeline.metrics_engine import load_events
from pipeline.metrics_engine import get_dwell_metrics

events = load_events()
dwell = get_dwell_metrics(events)
print(json.dumps(dwell, indent=2))
