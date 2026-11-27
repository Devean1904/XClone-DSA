import 'package:material_ui/material_ui.dart';

import '../state/feed_state.dart';
import '../widgets/widgets.dart';

/// S2 — Home feed.
class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key, required this.feed, this.onOpenProfile, this.onCompose});
  final FeedState feed;
  final void Function(int userId)? onOpenProfile;
  final VoidCallback? onCompose;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Home'),
        actions: [
          if (onCompose != null)
            Padding(
              padding: const EdgeInsets.only(right: 8),
              child: FilledButton.icon(
                onPressed: onCompose,
                icon: const Icon(Icons.edit, size: 18),
                label: const Text('New Post'),
              ),
            ),
        ],
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: onCompose,
        tooltip: 'Create tweet',
        child: const Icon(Icons.edit),
      ),
      body: RefreshIndicator(
        onRefresh: feed.refresh,
        child: _body(context),
      ),
    );
  }

  Widget _body(BuildContext context) {
    if (feed.loading && feed.tweets.isEmpty) {
      return const Center(child: CircularProgressIndicator());
    }
    if (feed.error != null && feed.tweets.isEmpty) {
      return ListView(
        children: [
          const SizedBox(height: 80),
          Icon(Icons.cloud_off, size: 64, color: Colors.grey[400]),
          const SizedBox(height: 8),
          Text(feed.error!, textAlign: TextAlign.center),
          const SizedBox(height: 8),
          Center(child: FilledButton.tonal(onPressed: feed.refresh, child: const Text('Retry'))),
        ],
      );
    }
    if (feed.tweets.isEmpty) {
      return ListView(
        children: [
          const SizedBox(height: 80),
          Icon(Icons.inbox, size: 64, color: Colors.grey[400]),
          const SizedBox(height: 8),
          const Text('No tweets yet — follow someone or post!',
              textAlign: TextAlign.center),
        ],
      );
    }
    return ListView.builder(
      itemCount: feed.tweets.length,
      itemBuilder: (ctx, i) =>
          TweetCard(tweet: feed.tweets[i], onOpenProfile: onOpenProfile),
    );
  }
}
