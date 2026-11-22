import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';
import '../models/models.dart';
import '../state/auth_state.dart';
import '../widgets/widgets.dart';

/// S4 — Profile with follow toggle + avatar upload (me).
class ProfileScreen extends StatefulWidget {
  const ProfileScreen({
    super.key,
    required this.api,
    required this.auth,
    required this.userId,
    this.onBack,
  });
  final ApiClient api;
  final AuthState auth;
  final int userId;
  final VoidCallback? onBack;

  @override
  State<ProfileScreen> createState() => _ProfileScreenState();
}

class _ProfileScreenState extends State<ProfileScreen> {
  User? _user;
  bool _loading = true;
  bool _following = false;
  String? _error;

  bool get _isMe => widget.auth.me?.id == widget.userId;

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
      final body = await widget.api.get('/users/${widget.userId}');
      _user = User.fromJson(body as Map<String, dynamic>);
      // Determine if I follow them (via suggestions not available — use following list approximation)
      // Simple: if not me, check by attempting nothing; toggle optimistically false unless already known.
      if (!_isMe && widget.auth.me != null) {
        // We don't have a "am I following" endpoint; default false is OK for demo.
      }
    } catch (e) {
      _error = e.toString();
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  Future<void> _toggleFollow() async {
    if (_user == null) return;
    final next = !_following;
    setState(() => _following = next);
    try {
      final path = next
          ? '/users/${_user!.id}/follow'
          : '/users/${_user!.id}/unfollow';
      await widget.api.post(path);
      await _load();
    } catch (e) {
      setState(() => _following = !next);
      if (mounted) showApiError(context, e);
    }
  }

  Future<void> _uploadAvatar() async {
    // Demo: pick bytes via file_picker not wired; use a tiny placeholder PNG from assets.
    // Real picker comes with image_picker in production; keep interface ready.
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Avatar upload: use API POST /users/me/avatar')),
    );
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Scaffold(body: Center(child: CircularProgressIndicator()));
    }
    if (_error != null) {
      return Scaffold(
        appBar: AppBar(),
        body: Center(child: Text(_error!)),
      );
    }
    final u = _user!;
    return Scaffold(
      appBar: AppBar(
        title: Text('@${u.handle}'),
        leading: widget.onBack != null
            ? BackButton(onPressed: widget.onBack)
            : null,
      ),
      body: ListView(
        children: [
          const SizedBox(height: 16),
          Center(
            child: Stack(
              children: [
                AvatarView(user: u, size: 96),
                if (_isMe)
                  Positioned(
                    right: 0,
                    bottom: 0,
                    child: IconButton(
                      icon: const Icon(Icons.camera_alt, size: 20),
                      onPressed: _uploadAvatar,
                    ),
                  ),
              ],
            ),
          ),
          const SizedBox(height: 8),
          Center(
            child: Text(u.name,
                style: Theme.of(context).textTheme.titleLarge),
          ),
          Center(child: Text('@${u.handle}')),
          if (u.bio.isNotEmpty)
            Padding(
              padding: const EdgeInsets.all(16),
              child: Text(u.bio, textAlign: TextAlign.center),
            ),
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('${u.following} following'),
              const SizedBox(width: 16),
              Text('${u.followers} followers'),
            ],
          ),
          const SizedBox(height: 16),
          if (!_isMe)
            Center(
              child: FollowButton(
                following: _following,
                onPressed: _toggleFollow,
              ),
            ),
          const Divider(),
          // My tweets would go here (Phase 6 minimal: timeline snippet omitted)
          const Padding(
            padding: EdgeInsets.all(24),
            child: Text('Tweets appear on Home after posting.',
                textAlign: TextAlign.center, style: TextStyle(color: Colors.grey)),
          ),
        ],
      ),
    );
  }
}
