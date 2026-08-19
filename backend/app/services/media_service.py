import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from app.core.config import settings

class MediaService:
    """
    Media Intelligence Service: Scans configured media folders and matches user queries
    (e.g., 'Play my music', 'Play Believer', 'Play project video').
    """

    def __init__(self):
        self.sandbox_dir = Path(settings.SANDBOX_DIR).resolve()
        self.media_dir = self.sandbox_dir / "media"
        self.media_dir.mkdir(parents=True, exist_ok=True)
        self.user_music_dir = Path.home() / "Music"
        self.user_videos_dir = Path.home() / "Videos"
        self.user_downloads_dir = Path.home() / "Downloads"

        self.supported_extensions = {".mp3", ".wav", ".flac", ".mp4", ".mkv", ".avi", ".mov", ".m4a", ".html"}

    def scan_media_files(self) -> List[Dict[str, Any]]:
        """
        Scans all available media directories and returns indexed list of media objects.
        """
        scanned_paths = [self.media_dir]
        if self.user_music_dir.exists():
            scanned_paths.append(self.user_music_dir)
        if self.user_videos_dir.exists():
            scanned_paths.append(self.user_videos_dir)
        if self.user_downloads_dir.exists():
            scanned_paths.append(self.user_downloads_dir)

        results = []
        for base_path in scanned_paths:
            try:
                for file_path in base_path.rglob("*"):
                    if file_path.is_file() and file_path.suffix.lower() in self.supported_extensions:
                        # Skip corrupt 0/minimal byte dummy files
                        if file_path.suffix.lower() == ".mp4" and file_path.stat().st_size < 1024:
                            continue
                        results.append({
                            "name": file_path.name,
                            "title": file_path.stem,
                            "extension": file_path.suffix.lower(),
                            "path": str(file_path),
                            "size_mb": round(file_path.stat().st_size / (1024 * 1024), 2),
                            "type": "audio" if file_path.suffix.lower() in [".mp3", ".wav", ".flac", ".m4a"] else "video"
                        })
            except Exception:
                continue
        return results

    def find_media(self, query: Optional[str] = None) -> Optional[Path]:
        """
        Finds the best matching media file for a natural language target.
        """
        all_media = self.scan_media_files()
        if not all_media:
            sample_media = [f for f in self.media_dir.glob("*") if f.is_file() and f.suffix.lower() in self.supported_extensions]
            if sample_media:
                return sample_media[0]
            return None

        if not query or query.lower() in ["my music", "music", "song", "audio", "video", "project video"]:
            # If asking for project video specifically
            if query and "video" in query.lower():
                for m in all_media:
                    if m["type"] == "video" or "video" in m["name"].lower() or "demo" in m["name"].lower():
                        return Path(m["path"])
            # Return first audio track or first media
            for m in all_media:
                if m["type"] == "audio":
                    return Path(m["path"])
            return Path(all_media[0]["path"])

        query_clean = query.lower().strip()
        
        # 1. Exact match on filename or stem
        for m in all_media:
            if query_clean == m["name"].lower() or query_clean == m["title"].lower():
                return Path(m["path"])

        # 2. Substring match
        for m in all_media:
            if query_clean in m["name"].lower() or query_clean in m["title"].lower():
                return Path(m["path"])

        # 3. Keyword token overlap
        tokens = query_clean.split()
        for m in all_media:
            if any(t in m["title"].lower() for t in tokens):
                return Path(m["path"])

        # Fallback to first available media file
        return Path(all_media[0]["path"])

media_service = MediaService()
