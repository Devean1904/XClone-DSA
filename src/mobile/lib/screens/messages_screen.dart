import 'package:material_ui/material_ui.dart';

import '../models/models.dart';
import '../state/chat_state.dart';
import '../widgets/widgets.dart';

/// F26 — Messages: inbox + full thread view.
class MessagesScreen extends StatelessWidget {
  const MessagesScreen({
    super.key,
    required this.chat,
    required this.authUserId,
    this.onOpenChat,
  });
  final ChatState chat;
  final int authUserId;
  final void Function(User partner)? onOpenChat;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Messages')),
      body: RefreshIndicator(
        onRefresh: chat.refreshInbox,
        child: _body(),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => _startNewChat(context),
        tooltip: 'New conversation',
        child: const Icon(Icons.chat),
      ),
    );
  }

  Future<void> _startNewChat(BuildContext context) async {
    final users = await chat.searchUsers('');
    if (!context.mounted) return;
    final pick = await showModalBottomSheet<User?>(
      context: context,
      builder: (ctx) => _SearchSheet(users: users),
    );
    if (pick != null && context.mounted) onOpenChat?.call(pick);
  }

  Widget _body() {
    if (chat.loading && chat.inbox.isEmpty) {
      return const Center(child: CircularProgressIndicator());
    }
    if (chat.error != null) {
      return ListView(
        children: [
          const SizedBox(height: 80),
          Icon(Icons.chat_bubble_outline, size: 64, color: Colors.grey[400]),
          const SizedBox(height: 8),
          Text(chat.error!, textAlign: TextAlign.center),
          const SizedBox(height: 8),
          Center(
            child: FilledButton.tonal(
              onPressed: chat.refreshInbox,
              child: const Text('Retry'),
            ),
          ),
        ],
      );
    }
    if (chat.inbox.isEmpty) {
      return ListView(
        children: [
          const SizedBox(height: 80),
          Icon(Icons.chat_bubble_outline, size: 64, color: Colors.grey[400]),
          const SizedBox(height: 8),
          Text('No conversations yet. Tap + to start one!',
              textAlign: TextAlign.center),
        ],
      );
    }
    return ListView.builder(
      itemCount: chat.inbox.length,
      itemBuilder: (_, i) => _ConvoTile(chat: chat, item: chat.inbox[i]),
    );
  }
}

class _ConvoTile extends StatelessWidget {
  const _ConvoTile({required this.chat, required this.item});
  final ChatState chat;
  final DMConversation item;

  @override
  Widget build(BuildContext context) {
    final u = item.user;
    return ListTile(
      leading: AvatarView(user: u),
      title: Text(u.name, style: const TextStyle(fontWeight: FontWeight.bold)),
      subtitle: Text('@${u.handle} · ${item.last.createdAt}'),
      trailing: item.unread > 0
          ? CircleAvatar(
              minRadius: 8,
              backgroundColor: Colors.deepPurple,
              child: Text('${item.unread}'),
            )
          : null,
      onTap: () => Navigator.push(
        context,
        MaterialPageRoute(
          builder: (_) => ChatThreadScreen(chat: chat, partner: u),
        ),
      ),
    );
  }
}

/// Full thread view.
class ChatThreadScreen extends StatefulWidget {
  const ChatThreadScreen({super.key, required this.chat, required this.partner});
  final ChatState chat;
  final User partner;

  @override
  State<ChatThreadScreen> createState() => _ChatThreadScreenState();
}

class _ChatThreadScreenState extends State<ChatThreadScreen> {
  final _ctrl = TextEditingController();
  final _scroll = ScrollController();

  @override
  void initState() {
    super.initState();
    widget.chat.openThread(widget.partner);
    _scrollDown();
    widget.chat.addListener(_onChatChange);
  }

  void _onChatChange() => _scrollDown();

  void _scrollDown() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      if (_scroll.hasClients) {
        _scroll.jumpTo(_scroll.position.maxScrollExtent);
      }
    });
  }

  Future<void> _send() async {
    final t = _ctrl.text.trim();
    if (t.isEmpty) return;
    try {
      await widget.chat.send(widget.partner.id, t);
      _ctrl.clear();
    } catch (e) {
      if (mounted) showApiError(context, e);
    } finally {
      _scrollDown();
    }
  }

  @override
  void dispose() {
    _ctrl.dispose();
    _scroll.dispose();
    widget.chat.removeListener(_onChatChange);
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final p = widget.chat.activePartner;
    return Scaffold(
      appBar: AppBar(
        title: Text(p == null ? 'DM' : p.name),
      ),
      body: Column(
        children: [
          Expanded(
            child: widget.chat.loading && widget.chat.thread.isEmpty
                ? const Center(child: CircularProgressIndicator())
                : ListView.builder(
                    controller: _scroll,
                    itemCount: widget.chat.thread.length,
                    itemBuilder: (_, i) => _bubble(widget.chat.thread[i]),
                  ),
          ),
          Row(
            children: [
              Expanded(
                child: Padding(
                  padding: const EdgeInsets.only(left: 8, bottom: 4),
                  child: TextField(
                    controller: _ctrl,
                    minLines: 1,
                    maxLines: null,
                    textInputAction: TextInputAction.send,
                    onSubmitted: (_) => _send(),
                    decoration: const InputDecoration.collapsed(hintText: 'Message'),
                  ),
                ),
              ),
              IconButton(
                icon: const Icon(Icons.send),
                onPressed: _ctrl.text.trim().isEmpty ? null : _send,
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _bubble(DM m) {
    final mine = m.senderId != widget.chat.activePartner?.id;
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 2),
      child: Container(
        padding: const EdgeInsets.all(10),
        constraints: const BoxConstraints(maxWidth: 280),
        decoration: BoxDecoration(
          color: mine ? Colors.deepPurple.shade500 : Colors.grey[800],
          borderRadius: BorderRadius.circular(16),
        ),
        child: Column(
          crossAxisAlignment:
              mine ? CrossAxisAlignment.end : CrossAxisAlignment.start,
          children: [
            Text(m.text, style: const TextStyle(color: Colors.white, fontSize: 15)),
            const SizedBox(height: 2),
            Text(
              m.createdAt,
              style: TextStyle(fontSize: 11, color: Colors.white.withAlpha(150)),
            ),
          ],
        ),
      ),
    );
  }
}

class _SearchSheet extends StatelessWidget {
  const _SearchSheet({required this.users});
  final List<User> users;

  @override
  Widget build(BuildContext context) {
    if (users.isEmpty) {
      return SizedBox(
        height: 240,
        child: const Center(child: Text('No accounts to message')),
      );
    }
    return SizedBox(
      height: 300,
      child: Column(
        children: [
          AppBar(title: const Text('Pick a conversation')),
          Expanded(
            child: ListView.builder(
              itemCount: users.length,
              itemBuilder: (_, i) => ListTile(
                leading: AvatarView(user: users[i]),
                title:
                    Text(users[i].name, style: const TextStyle(fontWeight: FontWeight.bold)),
                subtitle: Text('@${users[i].handle}'),
                onTap: () => Navigator.pop(context, users[i]),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
