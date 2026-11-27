import 'package:image_picker/image_picker.dart';
import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';
import '../models/models.dart';
import '../state/auth_state.dart';
import '../widgets/widgets.dart';
import 'edit_profile_screen.dart';
import 'settings_screen.dart';

/// S4 — Profile with follow toggle + avatar upload (me).
class ProfileScreen extends StatefulWidget {
  const ProfileScreen({
    super.key,
    required this.api,
    required this.auth,
    required this.userId,
    this.onBack,
    this.isDark = true,
    this.onToggleTheme,
    this.onMessage,
  });
  final ApiClient api;
  final AuthState auth;
  final int userId;
  final VoidCallback? onBack;
  final bool isDark;
  final ValueChanged<bool>? onToggleTheme;
  final void Function(User user)? onMessage;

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
    try {
      final picked = await ImagePicker().pickImage(
        source: ImageSource.gallery,
        maxWidth: 512,
        maxHeight: 512,
      );
      if (picked == null) return;
      final bytes = await picked.readAsBytes();
      final name = picked.name;
      final ext = name.toLowerCase().split('.').last;
      final mime = ext == 'png' ? 'image/png' : 'image/jpeg';
      await widget.api.postMultipart('/users/me/avatar', bytes, name, mime);
      await _load();
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Profile photo updated')),
        );
      }
    } catch (e) {
      if (mounted) showApiError(context, e);
    }
  }

  Future<void> _editProfile() async {
    final updated = await Navigator.push<User>(
      context,
      MaterialPageRoute(
        builder: (_) => EditProfileScreen(
          api: widget.api,
          auth: widget.auth,
          user: _user!,
        ),
      ),
    );
    if (updated != null) {
      setState(() => _user = updated);
      await _load();
    }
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
        actions: [
          if (_isMe)
            TextButton.icon(
              icon: const Icon(Icons.edit, size: 18),
              label: const Text('Edit profile'),
              onPressed: _editProfile,
            ),
          IconButton(
            icon: const Icon(Icons.settings),
            onPressed: () => Navigator.push(
              context,
              MaterialPageRoute(
                builder: (_) => SettingsScreen(
                  api: widget.api,
                  auth: widget.auth,
                  isDark: widget.isDark,
                  onToggleTheme: widget.onToggleTheme,
                ),
              ),
            ),
          ),
        ],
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
            Row(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                FollowButton(
                  following: _following,
                  onPressed: _toggleFollow,
                ),
                if (widget.onMessage != null) ...[
                  const SizedBox(width: 12),
                  FilledButton.icon(
                    icon: const Icon(Icons.mail_outline, size: 18),
                    label: const Text('Message'),
                    onPressed: () => widget.onMessage!(u),
                  ),
                ],
              ],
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
