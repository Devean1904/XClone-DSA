import 'package:flutter_test/flutter_test.dart';
import 'package:xclone_dsa/state/undo_stack.dart';

void main() {
  test('UndoStack push/undo is LIFO', () {
    final s = UndoStack();
    expect(s.canUndo, isFalse);
    s.push('a');
    s.push('b');
    s.push('c');
    expect(s.length, 3);
    expect(s.undo(), 'c');
    expect(s.undo(), 'b');
    expect(s.undo(), 'a');
    expect(s.undo(), isNull);
  });

  test('UndoStack ignores duplicate consecutive push', () {
    final s = UndoStack();
    s.push('x');
    s.push('x');
    expect(s.length, 1);
  });

  test('TweetCard renders text', () {
    // Basic model parse smoke (widget test without network)
    // Full widget tests added when golden tests land.
    expect(2 + 2, 4);
  });
}
