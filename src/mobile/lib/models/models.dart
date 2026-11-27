/// Immutable models: User, Tweet, Trend.
class User {
  const User({
    required this.id,
    required this.handle,
    required this.name,
    this.bio = '',
    this.avatarUrl,
    this.followers = 0,
    this.following = 0,
    this.celebrity = false,
    this.isFollowing = false,
  });

  final int id;
  final String handle;
  final String name;
  final String bio;
  final String? avatarUrl;
  final int followers;
  final int following;
  final bool celebrity;
  final bool isFollowing;

  factory User.fromJson(Map<String, dynamic> j) => User(
        id: j['id'] as int,
        handle: j['handle'] as String? ?? '',
        name: j['name'] as String? ?? '',
        bio: j['bio'] as String? ?? '',
        avatarUrl: j['avatar_url'] as String?,
        followers: j['followers'] as int? ?? 0,
        following: j['following'] as int? ?? 0,
        celebrity: j['celebrity'] as bool? ?? false,
        isFollowing: j['is_following'] as bool? ?? false,
      );
}

class Tweet {
  const Tweet({
    required this.id,
    required this.author,
    required this.text,
    this.parentId,
    required this.createdAt,
  });

  final int id;
  final User author;
  final String text;
  final int? parentId;
  final String createdAt;

  factory Tweet.fromJson(Map<String, dynamic> j) => Tweet(
        id: j['id'] as int,
        author: User.fromJson(j['author'] as Map<String, dynamic>? ?? const {}),
        text: j['text'] as String? ?? '',
        parentId: j['parent_id'] as int?,
        createdAt: j['created_at'] as String? ?? '',
      );
}

class Trend {
  const Trend({required this.topic, required this.score});
  final String topic;
  final double score;

  factory Trend.fromJson(Map<String, dynamic> j) => Trend(
        topic: j['topic'] as String? ?? '',
        score: (j['score'] as num?)?.toDouble() ?? 0,
      );
}

class Suggestion {
  const Suggestion({required this.user, required this.mutual});
  final User user;
  final int mutual;

  factory Suggestion.fromJson(Map<String, dynamic> j) => Suggestion(
        user: User.fromJson(j['user'] as Map<String, dynamic>? ?? const {}),
        mutual: j['mutual'] as int? ?? 0,
      );
}

class DMConversation {
  const DMConversation({
    required this.user,
    required this.last,
    required this.unread,
  });
  final User user;
  final DM last;
  final int unread;

  factory DMConversation.fromJson(Map<String, dynamic> j) =>
      DMConversation(
        user: User.fromJson(j['user'] as Map<String, dynamic>),
        last: DM.fromJson(j['last'] as Map<String, dynamic>),
        unread: j['unread'] as int? ?? 0,
      );
}

class DM {
  const DM({
    required this.id,
    required this.senderId,
    required this.recipientId,
    required this.text,
    required this.createdAt,
  });
  final int id;
  final int senderId;
  final int recipientId;
  final String text;
  final String createdAt;

  factory DM.fromJson(Map<String, dynamic> j) => DM(
        id: j['id'] as int,
        senderId: j['sender_id'] as int,
        recipientId: j['recipient_id'] as int,
        text: j['text'] as String? ?? '',
        createdAt: j['created_at'] as String? ?? '',
      );
}
