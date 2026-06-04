"""
pipeline/run_pipeline.py
Orchestrates processing of all camera feeds.

Usage:
    python pipeline/run_pipeline.py                # Store 1 (default)
    python pipeline/run_pipeline.py --store 2      # Store 2
    python pipeline/run_pipeline.py --store all    # Both stores
"""

import sys
import json
import argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from loguru import logger

sys.path.insert(0, str(Path(__file__).parent.parent))
from config import (
    VIDEO_DIR, EVENTS_FILE, CAMERA_CONFIG,
    STORE_ID, STORE_CODE, ZONE_CONFIG,
    STORE2_VIDEO_DIR, STORE2_CAMERA_CONFIG, STORE2_ZONE_CONFIG,
    STORE2_ID, STORE2_CODE,
)
from pipeline.tracker import CameraTracker
from pipeline.reid import resolve_global_ids

GLOBAL_IDS_FILE = EVENTS_FILE.parent / "global_ids.json"


def _jobs_for_store(store_num: int):
    """Return list of (cam_id, video_path, store_id, store_code, zone_cfg)."""
    if store_num == 1:
        jobs = []
        for cam_id, cam_cfg in CAMERA_CONFIG.items():
            video_path = VIDEO_DIR / f"{cam_id}.mp4"
            if video_path.exists():
                jobs.append((cam_id, video_path, STORE_ID, STORE_CODE,
                              ZONE_CONFIG.get(cam_id, [])))
            else:
                logger.warning(f"[Store 1] Video not found: {video_path}")
        return jobs

    elif store_num == 2:
        jobs = []
        for cam_id, cam_cfg in STORE2_CAMERA_CONFIG.items():
            video_path = STORE2_VIDEO_DIR / cam_cfg["file"]
            if video_path.exists():
                jobs.append((cam_id, video_path, STORE2_ID, STORE2_CODE,
                              STORE2_ZONE_CONFIG.get(cam_id, [])))
            else:
                logger.warning(f"[Store 2] Video not found: {video_path}")
        return jobs

    return []


def process_camera(
    camera_id:  str,
    video_path: Path,
    store_id:   str,
    store_code: str,
    zone_cfg:   list,
    id_start:   int = 0,
) -> dict:
    """Process a single camera feed. Returns a summary dict."""
    logger.info(f"Starting {camera_id} → {video_path.name}")
    tracker = CameraTracker(
        camera_id        = camera_id,
        video_path       = str(video_path),
        events_file      = EVENTS_FILE,
        store_id         = store_id,
        store_code       = store_code,
        zone_config      = zone_cfg,
        id_counter_start = id_start,
    )
    tracker.process()
    return {
        "camera":     camera_id,
        "store_id":   store_id,
        "entries":    tracker.entry_count,
        "exits":      tracker.exit_count,
        "staff":      len(tracker.staff_ids),
        "signatures": tracker.get_track_signatures(),
        "id_end":     tracker._id_counter,
    }


def main():
    parser = argparse.ArgumentParser(description="Store Intelligence Pipeline")
    parser.add_argument(
        "--store",
        default="1",
        choices=["1", "2", "all"],
        help="Which store to process (1, 2, or all). Default: 1",
    )
    args = parser.parse_args()

    logger.info("=" * 60)
    logger.info(f"Store Intelligence Pipeline — store={args.store}")
    logger.info("=" * 60)

    # Collect jobs
    if args.store == "all":
        jobs = _jobs_for_store(1) + _jobs_for_store(2)
    else:
        jobs = _jobs_for_store(int(args.store))

    if not jobs:
        logger.error("No video files found. Check data/videos/ and data/videos/store2/")
        sys.exit(1)

    # Clear old events
    if EVENTS_FILE.exists():
        EVENTS_FILE.unlink()
        logger.info("Cleared old events file")

    # Process all cameras in parallel (one thread per camera)
    summaries  = []
    id_counter = 0   # shared counter base; each camera starts from previous end

    with ThreadPoolExecutor(max_workers=min(len(jobs), 8)) as pool:
        futures = {
            pool.submit(
                process_camera,
                cam, path, sid, scode, zones, id_counter + i * 10000
            ): cam
            for i, (cam, path, sid, scode, zones) in enumerate(jobs)
        }
        for future in as_completed(futures):
            cam = futures[future]
            try:
                summary = future.result()
                summaries.append(summary)
                logger.info(
                    f"✓ {summary['camera']} ({summary['store_id']}): "
                    f"entries={summary['entries']} exits={summary['exits']}"
                )
            except Exception as e:
                logger.error(f"✗ {cam} failed: {e}")

    # ── Cross-camera ReID ─────────────────────────────────────────────────
    all_signatures = []
    for s in summaries:
        all_signatures.extend(s.pop("signatures", []))

    reid_summary = {"unique_people": 0, "total_local_tracks": 0, "cross_camera": []}
    try:
        mapping, reid_summary = resolve_global_ids(all_signatures)
        serializable = {f"{cam}:{tid}": gid for (cam, tid), gid in mapping.items()}
        with open(GLOBAL_IDS_FILE, "w") as f:
            json.dump({"mapping": serializable, "summary": reid_summary}, f, indent=2)
        logger.info(f"Global IDs written → {GLOBAL_IDS_FILE}")
        try:
            from pipeline.metrics_engine import get_reid_summary
            get_reid_summary.cache_clear()
        except Exception:
            pass
    except Exception as e:
        logger.error(f"ReID resolution failed: {e}")

    # ── Aggregate summary ──────────────────────────────────────────────────
    total_entries = sum(s["entries"] for s in summaries)
    total_exits   = sum(s["exits"]   for s in summaries)
    total_staff   = sum(s["staff"]   for s in summaries)

    summary_path = EVENTS_FILE.parent / "pipeline_summary.json"
    summary_data = {
        "stores_processed":    list({s["store_id"] for s in summaries}),
        "cameras_processed":   len(summaries),
        "total_entries":       total_entries,
        "total_exits":         total_exits,
        "staff_detected":      total_staff,
        "unique_people_reid":  reid_summary.get("unique_people", 0),
        "cross_camera_matches": len(reid_summary.get("cross_camera", [])),
        "per_camera":          summaries,
    }
    with open(summary_path, "w") as f:
        json.dump(summary_data, f, indent=2)

    logger.info("=" * 60)
    logger.info(f"Pipeline complete. Entries={total_entries}, Exits={total_exits}")
    logger.info(f"Summary → {summary_path}")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
