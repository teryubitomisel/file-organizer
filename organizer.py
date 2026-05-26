import os, shutil, json
from datetime import datetime
from pathlib import Path

RULES = {
    "images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp"],
    "documents": [".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt"],
    "videos": [".mp4", ".avi", ".mkv", ".mov", ".wmv", ".flv"],
    "audio": [".mp3", ".wav", ".flac", ".ogg", ".aac", ".wma"],
    "archives": [".zip", ".tar", ".gz", ".rar", ".7z", ".bz2"],
    "code": [".py", ".js", ".ts", ".java", ".cpp", ".go", ".rs"],
}

class FileOrganizer:
    def __init__(self, source_dir, mode="type"):
        self.source = Path(source_dir)
        self.mode = mode
        self.log = []
    
    def categorize(self, filepath):
        ext = filepath.suffix.lower()
        for category, extensions in RULES.items():
            if ext in extensions:
                return category
        return "other"
    
    def organize_by_type(self, dry_run=False):
        for f in self.source.iterdir():
            if f.is_file():
                category = self.categorize(f)
                dest_dir = self.source / category
                if not dry_run:
                    dest_dir.mkdir(exist_ok=True)
                    shutil.move(str(f), str(dest_dir / f.name))
                self.log.append({"file": f.name, "to": category, "action": "moved" if not dry_run else "would_move"})
        return self.log
    
    def organize_by_date(self, dry_run=False):
        for f in self.source.iterdir():
            if f.is_file():
                mtime = datetime.fromtimestamp(f.stat().st_mtime)
                folder = mtime.strftime("%Y-%m")
                dest_dir = self.source / folder
                if not dry_run:
                    dest_dir.mkdir(exist_ok=True)
                    shutil.move(str(f), str(dest_dir / f.name))
                self.log.append({"file": f.name, "to": folder})
        return self.log
    
    def summary(self):
        from collections import Counter
        cats = Counter(e.get("to") for e in self.log)
        return dict(cats)

if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "."
    org = FileOrganizer(path)
    result = org.organize_by_type(dry_run=True)
    print(f"Would organize {len(result)} files:")
    print(json.dumps(org.summary(), indent=2))
