from pathlib import Path
from typing import Optional

# ---------- 文件浏览器状态 ----------
class FileBrowser:
    def __init__(self):
        self.base_path: Optional[Path] = None
        self.current_path: Optional[Path] = None
        self.selected: Optional[str] = None  # 当前选中项的名称（相对 current_path）

    def init(self, base: str):
        self.base_path = Path(base).resolve()
        self.current_path = self.base_path
        self.selected = None

    def list_contents(self) -> list:
        """返回当前目录下的文件和文件夹列表（不包括隐藏文件）"""
        if not self.current_path or not self.current_path.is_dir():
            return []
        items = []
        try:
            for entry in self.current_path.iterdir():
                # 忽略隐藏文件（以 . 开头）
                if entry.name.startswith('.'):
                    continue
                items.append({
                    'name': entry.name,
                    'is_dir': entry.is_dir(),
                    'path': entry,
                })
        except PermissionError:
            pass
        # 排序：目录在前，然后按名称排序
        items.sort(key=lambda x: (not x['is_dir'], x['name'].lower()))
        return items

    def get_selected_path(self) -> Optional[Path]:
        if self.selected is None:
            return None
        target = self.current_path / self.selected
        if target.exists():
            return target
        return None

    def can_go_up(self) -> bool:
        """判断是否可以返回上一级（不能超出 base_path）"""
        if self.current_path is None or self.base_path is None:
            return False
        return self.current_path != self.base_path

    # ---------- 工具函数 ----------
    def is_subpath(self, child: Path, parent: Path) -> bool:
        """判断 child 是否在 parent 目录下（包括子目录）"""
        try:
            child.resolve().relative_to(parent.resolve())
            return True
        except ValueError:
            return False

    def safe_path(self, user_path: str, base_path: Path) -> Optional[Path]:
        """将用户输入的路径限制在 base_path 内，防止目录遍历攻击"""
        try:
            p = (base_path / user_path).resolve()
            if self.is_subpath(p, base_path):
                return p
            return None
        except Exception:
            return None