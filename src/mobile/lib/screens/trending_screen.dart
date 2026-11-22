import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';
import '../models/models.dart';
import '../widgets/widgets.dart';

/// S6 — Trending (AVL top-k).
class TrendingScreen extends StatefulWidget {
  const TrendingScreen({super.key, required this.api});
  final ApiClient api;

  @override
  State<TrendingScreen> createState() => _TrendingScreenState();
}

class _TrendingScreenState extends State<TrendingScreen> {
  List<Trend> _topics = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final body = await widget.api.get('/trending');
      _topics = (body['topics'] as List? ?? const [])
          .map((t) => Trend.fromJson(t as Map<String, dynamic>))
          .toList();
    } catch (e) {
      _error = e.toString();
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Trending'),
        actions: [
          IconButton(icon: const Icon(Icons.refresh), onPressed: _load),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text(_error!))
              : RefreshIndicator(
                  onRefresh: _load,
                  child: ListView.builder(
                    itemCount: _topics.length,
                    itemBuilder: (ctx, i) =>
                        TrendTile(rank: i + 1, trend: _topics[i]),
                  ),
                ),
    );
  }
}
