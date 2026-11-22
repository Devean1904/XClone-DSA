/// Client-side undo Stack for compose (FR-051) — LIFO snapshots.
class UndoStack {
  final List<String> _items = [];

  int get length => _items.length;
  bool get canUndo => _items.isNotEmpty;

  void push(String snapshot) {
    if (_items.isNotEmpty && _items.last == snapshot) return;
    _items.add(snapshot);
    // Bound stack to avoid unbounded growth
    if (_items.length > 50) _items.removeAt(0);
  }

  String? undo() {
    if (_items.isEmpty) return null;
    return _items.removeLast();
  }

  void clear() => _items.clear();
}
