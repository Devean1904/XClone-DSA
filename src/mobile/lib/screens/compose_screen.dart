import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';
import '../state/undo_stack.dart';
import '../widgets/widgets.dart';

/// S3 — Compose with local undo Stack (FR-051).
class ComposeScreen extends StatefulWidget {
  const ComposeScreen({super.key, required this.api, required this.onPosted});
  final ApiClient api;
  final VoidCallback onPosted;

  @override
  State<ComposeScreen> createState() => _ComposeScreenState();
}

class _ComposeScreenState extends State<ComposeScreen> {
  final _controller = TextEditingController();
  final _undo = UndoStack();
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _controller.addListener(_onChanged);
  }

  void _onChanged() {
    // Push snapshot on each change (bounded stack)
    _undo.push(_controller.text);
    setState(() {}); // refresh Undo button state
  }

  void _undoAction() {
    final prev = _undo.undo();
    if (prev != null) {
      _controller.removeListener(_onChanged);
      _controller.text = prev;
      _controller.addListener(_onChanged);
      setState(() {});
    }
  }

  Future<void> _post() async {
    final text = _controller.text.trim();
    if (text.isEmpty) return;
    setState(() => _busy = true);
    try {
      await widget.api.post('/tweets', body: {'text': text});
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Posted!')),
        );
        widget.onPosted();
        Navigator.pop(context);
      }
    } catch (e) {
      if (mounted) showApiError(context, e);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final remaining = 280 - _controller.text.length;
    return Scaffold(
      appBar: AppBar(
        title: const Text('New post'),
        actions: [
          IconButton(
            icon: const Icon(Icons.undo),
            tooltip: 'Undo (${_undo.length})',
            onPressed: _undo.canUndo ? _undoAction : null,
          ),
          TextButton(
            onPressed: _busy ? null : _post,
            child: _busy
                ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2))
                : const Text('Post'),
          ),
        ],
      ),
      body: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Expanded(
              child: TextField(
                controller: _controller,
                maxLines: null,
                expands: true,
                maxLength: 280,
                decoration: const InputDecoration(
                  hintText: "What's happening?",
                  border: InputBorder.none,
                  counterText: '',
                ),
              ),
            ),
            Align(
              alignment: Alignment.centerRight,
              child: Text('$remaining left',
                  style: TextStyle(
                      color: remaining < 0 ? Colors.red : Colors.grey[600])),
            ),
          ],
        ),
      ),
    );
  }
}
