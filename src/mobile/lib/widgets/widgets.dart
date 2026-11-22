import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';
import '../config/base_url.dart';
import '../models/models.dart';

/// Reusable tweet card (COMPONENT_LIBRARY).
class TweetCard extends StatelessWidget {
  const TweetCard({super.key, required this.tweet, this.onOpenProfile});

  final Tweet tweet;
  final void Function(int userId)? onOpenProfile;

  @override
  Widget build(BuildContext context) {
    final a = tweet.author;
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      child: ListTile(
        leading: CircleAvatar(
          backgroundImage: a.avatarUrl != null
              ? NetworkImage('${BaseUrl.value}${a.avatarUrl}')
              : null,
          child: a.avatarUrl == null
              ? Text(a.name.isNotEmpty ? a.name[0].toUpperCase() : '?')
              : null,
        ),
        title: Row(
          children: [
            Text(a.name,
                style: const TextStyle(fontWeight: FontWeight.bold)),
            const SizedBox(width: 6),
            Text('@${a.handle}',
                style: TextStyle(color: Colors.grey[600], fontSize: 13)),
          ],
        ),
        subtitle: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const SizedBox(height: 4),
            Text(tweet.text),
            const SizedBox(height: 4),
            Text(tweet.createdAt,
                style: TextStyle(color: Colors.grey[500], fontSize: 12)),
          ],
        ),
        onTap: () => onOpenProfile?.call(a.id),
      ),
    );
  }
}

/// Avatar with initials fallback.
class AvatarView extends StatelessWidget {
  const AvatarView({super.key, required this.user, this.size = 40});
  final User user;
  final double size;

  @override
  Widget build(BuildContext context) {
    return CircleAvatar(
      radius: size / 2,
      backgroundImage: user.avatarUrl != null
          ? NetworkImage('${BaseUrl.value}${user.avatarUrl}')
          : null,
      child: user.avatarUrl == null
          ? Text(user.name.isNotEmpty ? user.name[0].toUpperCase() : '?')
          : null,
    );
  }
}

/// Follow / Following toggle.
class FollowButton extends StatelessWidget {
  const FollowButton({
    super.key,
    required this.following,
    required this.onPressed,
    this.loading = false,
  });
  final bool following;
  final VoidCallback? onPressed;
  final bool loading;

  @override
  Widget build(BuildContext context) {
    if (loading) return const SizedBox(width: 24, height: 24, child: CircularProgressIndicator(strokeWidth: 2));
    return FilledButton.tonal(
      onPressed: onPressed,
      child: Text(following ? 'Following' : 'Follow'),
    );
  }
}

/// Who-to-follow card.
class SuggestionCard extends StatelessWidget {
  const SuggestionCard({
    super.key,
    required this.suggestion,
    required this.onFollow,
    this.following = false,
  });
  final Suggestion suggestion;
  final VoidCallback onFollow;
  final bool following;

  @override
  Widget build(BuildContext context) {
    final u = suggestion.user;
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      child: ListTile(
        leading: AvatarView(user: u),
        title: Text(u.name, style: const TextStyle(fontWeight: FontWeight.bold)),
        subtitle: Text('@${u.handle} · ${suggestion.mutual} mutual'),
        trailing: FollowButton(following: following, onPressed: onFollow),
      ),
    );
  }
}

/// Trending rank tile.
class TrendTile extends StatelessWidget {
  const TrendTile({super.key, required this.rank, required this.trend});
  final int rank;
  final Trend trend;

  @override
  Widget build(BuildContext context) {
    return ListTile(
      leading: CircleAvatar(child: Text('$rank')),
      title: Text(trend.topic, style: const TextStyle(fontWeight: FontWeight.w600)),
      subtitle: Text('score ${trend.score}'),
    );
  }
}

/// Show API error as snackbar with trace id.
void showApiError(BuildContext context, Object error) {
  String msg = error.toString();
  if (error is ApiException) {
    msg = error.detail;
    if (error.traceId != null) msg += ' [${error.traceId}]';
  }
  ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(msg)));
}
