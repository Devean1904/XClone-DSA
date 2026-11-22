import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';
import '../models/models.dart';
import '../widgets/widgets.dart';

/// S7 — Who to follow (2-hop BFS suggestions).
class WhoToFollowScreen extends StatefulWidget {
  const WhoToFollowScreen({super.key, required this.api, this.onOpenProfile});
  final ApiClient api;
  final void Function(int userId)? onOpenProfile;

  @override
  State<WhoToFollowScreen> createState() => _WhoToFollowScreenState();
}

class _WhoToFollowScreenState extends State<WhoToFollowScreen> {
  List<Suggestion> _users = [];
  bool _loading = true;
  String? _error;
  final Set<int> _followed = {};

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
      final body = await widget.api.get('/suggestions');
      _users = (body['users'] as List? ?? const [])
          .map((s) => Suggestion.fromJson(s as Map<String, dynamic>))
          .toList();
    } catch (e) {
      _error = e.toString();
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _follow(Suggestion s) async {
    setState(() => _followed.add(s.user.id));
    try {
      await widget.api.post('/users/${s.user.id}/follow');
      if (mounted) {
        ScaffoldMessenger.of(context)
            .showSnackBar(SnackBar(content: Text('Following @${s.user.handle}')));
      }
    } catch (e) {
      setState(() => _followed.remove(s.user.id));
      if (mounted) showApiError(context, e);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Who to follow'),
        actions: [
          IconButton(icon: const Icon(Icons.refresh), onPressed: _load),
        ],
      ),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text(_error!))
              : ListView(
                  children: _users.map(
                    (s) => SuggestionCard(
                      suggestion: s,
                      following: _followed.contains(s.user.id),
                      onFollow: () => _follow(s),
                    ),
                  ).toList(),
                ),
    );
  }
}
