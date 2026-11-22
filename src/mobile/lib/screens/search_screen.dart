import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';
import '../models/models.dart';
import '../widgets/widgets.dart';

/// S5 — Search with 200ms debounce suggestions (FR-041, FR-042).
class SearchScreen extends StatefulWidget {
  const SearchScreen({super.key, required this.api, this.onOpenProfile});
  final ApiClient api;
  final void Function(int userId)? onOpenProfile;

  @override
  State<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends State<SearchScreen> {
  final _controller = TextEditingController();
  Timer? _debounce;
  List<String> _suggestions = [];
  List<Tweet> _results = [];
  bool _searching = false;

  @override
  void dispose() {
    _debounce?.cancel();
    _controller.dispose();
    super.dispose();
  }

  void _onChanged(String q) {
    _debounce?.cancel();
    if (q.isEmpty) {
      setState(() {
        _suggestions = [];
        _results = [];
      });
      return;
    }
    _debounce = Timer(const Duration(milliseconds: 200), () => _suggest(q));
  }

  Future<void> _suggest(String q) async {
    try {
      final body = await widget.api.get('/suggest', query: {'q': q});
      if (mounted) {
        setState(() {
          _suggestions =
              (body['suggestions'] as List? ?? const []).cast<String>();
        });
      }
    } catch (_) {
      // suggestions are best-effort
    }
  }

  Future<void> _search(String q) async {
    if (q.isEmpty) return;
    setState(() => _searching = true);
    try {
      final body = await widget.api.get('/search', query: {'q': q});
      if (mounted) {
        setState(() {
          _results = (body['tweets'] as List? ?? const [])
              .map((t) => Tweet.fromJson(t as Map<String, dynamic>))
              .toList();
          _suggestions = [];
        });
      }
    } catch (e) {
      if (mounted) showApiError(context, e);
    } finally {
      if (mounted) setState(() => _searching = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: TextField(
          controller: _controller,
          autofocus: true,
          decoration: const InputDecoration(
            hintText: 'Search tweets…',
            border: InputBorder.none,
          ),
          onSubmitted: _search,
          onChanged: _onChanged,
        ),
        actions: [
          IconButton(
            icon: const Icon(Icons.search),
            onPressed: () => _search(_controller.text),
          ),
        ],
      ),
      body: ListView(
        children: [
          if (_searching) const LinearProgressIndicator(),
          ..._suggestions.map(
            (s) => ListTile(
              leading: const Icon(Icons.search),
              title: Text(s),
              onTap: () {
                _controller.text = s;
                _search(s);
              },
            ),
          ),
          ..._results.map(
            (t) => TweetCard(tweet: t, onOpenProfile: widget.onOpenProfile),
          ),
          if (_results.isEmpty && _suggestions.isEmpty && _controller.text.isNotEmpty)
            const Padding(
              padding: EdgeInsets.all(32),
              child: Text('No results', textAlign: TextAlign.center),
            ),
        ],
      ),
    );
  }
}
