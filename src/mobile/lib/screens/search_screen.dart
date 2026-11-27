import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';
import '../models/models.dart';
import '../widgets/widgets.dart';

/// S5 — Search users + tweets with 200ms debounce suggestions (FR-041, FR-042).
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
  List<User> _users = [];
  final Map<int, bool> _followingState = {};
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
    if (q.trim().isEmpty) {
      setState(() {
        _suggestions = [];
        _users = [];
        _results = [];
      });
      return;
    }
    _debounce = Timer(const Duration(milliseconds: 200), () {
      _suggest(q);
      _searchUsers(q);
    });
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

  Future<void> _searchUsers(String q) async {
    final trimmed = q.trim();
    if (trimmed.isEmpty) return;
    try {
      final body = await widget.api.get('/search/users', query: {'q': trimmed});
      if (mounted) {
        final list = (body['users'] as List? ?? const [])
            .map((u) => User.fromJson(u as Map<String, dynamic>))
            .toList();
        setState(() {
          _users = list;
          for (final u in list) {
            _followingState.putIfAbsent(u.id, () => u.isFollowing);
          }
        });
      }
    } catch (_) {
      // best-effort while typing
    }
  }

  Future<void> _search(String q) async {
    final trimmed = q.trim();
    if (trimmed.isEmpty) return;
    setState(() => _searching = true);
    try {
      final results = await Future.wait([
        widget.api.get('/search', query: {'q': trimmed}),
        widget.api.get('/search/users', query: {'q': trimmed}).catchError((_) => {'users': []}),
      ]);
      if (mounted) {
        final tweetBody = results[0] as Map<String, dynamic>;
        final userBody = results[1] as Map<String, dynamic>;
        final userList = (userBody['users'] as List? ?? const [])
            .map((u) => User.fromJson(u as Map<String, dynamic>))
            .toList();
        setState(() {
          _results = (tweetBody['tweets'] as List? ?? const [])
              .map((t) => Tweet.fromJson(t as Map<String, dynamic>))
              .toList();
          _users = userList;
          for (final u in userList) {
            _followingState[u.id] = u.isFollowing;
          }
          _suggestions = [];
        });
      }
    } catch (e) {
      if (mounted) showApiError(context, e);
    } finally {
      if (mounted) setState(() => _searching = false);
    }
  }

  Future<void> _toggleFollow(User u) async {
    final currentlyFollowing = _followingState[u.id] ?? u.isFollowing;
    final next = !currentlyFollowing;
    setState(() => _followingState[u.id] = next);
    try {
      final path = next ? '/users/${u.id}/follow' : '/users/${u.id}/unfollow';
      await widget.api.post(path);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(next ? 'Following @${u.handle}' : 'Unfollowed @${u.handle}'),
            duration: const Duration(seconds: 1),
          ),
        );
      }
    } catch (e) {
      if (mounted) {
        setState(() => _followingState[u.id] = currentlyFollowing);
        showApiError(context, e);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final hasQuery = _controller.text.trim().isNotEmpty;
    return Scaffold(
      appBar: AppBar(
        title: TextField(
          controller: _controller,
          autofocus: true,
          decoration: const InputDecoration(
            hintText: 'Search users (@handle) or tweets…',
            border: InputBorder.none,
          ),
          onSubmitted: _search,
          onChanged: _onChanged,
        ),
        actions: [
          if (hasQuery)
            IconButton(
              icon: const Icon(Icons.clear),
              onPressed: () {
                _controller.clear();
                _onChanged('');
              },
            ),
          IconButton(
            icon: const Icon(Icons.search),
            onPressed: () => _search(_controller.text),
          ),
        ],
      ),
      body: ListView(
        children: [
          if (_searching) const LinearProgressIndicator(),
          if (_users.isNotEmpty) ...[
            const Padding(
              padding: EdgeInsets.fromLTRB(16, 12, 16, 4),
              child: Text(
                'People',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 15),
              ),
            ),
            ..._users.map(
              (u) => Card(
                margin: const EdgeInsets.symmetric(horizontal: 8, vertical: 3),
                child: ListTile(
                  leading: AvatarView(user: u),
                  title: Text(u.name, style: const TextStyle(fontWeight: FontWeight.bold)),
                  subtitle: Text('@${u.handle} · ${u.followers} followers'),
                  trailing: FollowButton(
                    following: _followingState[u.id] ?? u.isFollowing,
                    onPressed: () => _toggleFollow(u),
                  ),
                  onTap: () => widget.onOpenProfile?.call(u.id),
                ),
              ),
            ),
            const Divider(),
          ],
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
          if (_results.isNotEmpty) ...[
            const Padding(
              padding: EdgeInsets.fromLTRB(16, 12, 16, 4),
              child: Text(
                'Tweets',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 15),
              ),
            ),
            ..._results.map(
              (t) => TweetCard(tweet: t, onOpenProfile: widget.onOpenProfile),
            ),
          ],
          if (_users.isEmpty && _results.isEmpty && _suggestions.isEmpty && hasQuery && !_searching)
            const Padding(
              padding: EdgeInsets.all(32),
              child: Text('No users or tweets found', textAlign: TextAlign.center),
            ),
        ],
      ),
    );
  }
}
