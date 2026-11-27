import 'dart:async';

import 'package:material_ui/material_ui.dart';

import '../models/models.dart';
import '../state/chat_state.dart';
import '../widgets/widgets.dart';

/// F26 — Messages: inbox + search bar + full thread view.
class MessagesScreen extends StatefulWidget {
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
  State<MessagesScreen> createState() => _MessagesScreenState();
}

class _MessagesScreenState extends State<MessagesScreen> {
  final _searchCtrl = TextEditingController();
  Timer? _debounce;
  List<User> _searchResults = [];
  bool _searching = false;

  @override
  void initState() {
    super.initState();
    widget.chat.addListener(_onChatChanged);
  }

  void _onChatChanged() {
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    widget.chat.removeListener(_onChatChanged);
    _debounce?.cancel();
    _searchCtrl.dispose();
    super.dispose();
  }

  void _onSearchChanged(String q) {
    _debounce?.cancel();
    final trimmed = q.trim();
    if (trimmed.isEmpty) {
      setState(() {
        _searchResults = [];
        _searching = false;
      });
      return;
    }
    setState(() => _searching = true);
    _debounce = Timer(const Duration(milliseconds: 200), () => _runSearch(trimmed));
  }

  Future<void> _runSearch(String q) async {
    try {
      final users = await widget.chat.searchUsers(q);
      if (mounted) {
        setState(() {
          _searchResults = users;
          _searching = false;
        });
      }
    } catch (_) {
      if (mounted) setState(() => _searching = false);
    }
  }

  void _openUserChat(User u) {
    if (widget.onOpenChat != null) {
      widget.onOpenChat!(u);
    } else {
      Navigator.push(
        context,
        MaterialPageRoute(
          builder: (_) => ChatThreadScreen(chat: widget.chat, partner: u),
        ),
      );
    }
  }

  Future<void> _startNewChat(BuildContext context) async {
    final pick = await showModalBottomSheet<User?>(
      context: context,
      isScrollControlled: true,
      builder: (ctx) => _SearchSheet(chat: widget.chat),
    );
    if (pick != null && context.mounted) _openUserChat(pick);
  }

  @override
  Widget build(BuildContext context) {
    final query = _searchCtrl.text.trim();
    return Scaffold(
      appBar: AppBar(title: const Text('Messages')),
      body: Column(
        children: [
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 8, 12, 4),
            child: TextField(
              controller: _searchCtrl,
              onChanged: _onSearchChanged,
              decoration: InputDecoration(
                hintText: 'Search handles to chat (e.g. @ada0)…',
                prefixIcon: const Icon(Icons.search),
                suffixIcon: query.isNotEmpty
                    ? IconButton(
                        icon: const Icon(Icons.clear),
                        onPressed: () {
                          _searchCtrl.clear();
                          _onSearchChanged('');
                        },
                      )
                    : null,
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(24),
                ),
                isDense: true,
              ),
            ),
          ),
          if (_searching) const LinearProgressIndicator(),
          Expanded(
            child: query.isNotEmpty
                ? _buildSearchResults()
                : RefreshIndicator(
                    onRefresh: widget.chat.refreshInbox,
                    child: _body(),
                  ),
          ),
        ],
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () => _startNewChat(context),
        tooltip: 'New conversation',
        child: const Icon(Icons.chat),
      ),
    );
  }

  Widget _buildSearchResults() {
    if (_searchResults.isEmpty && !_searching) {
      return const Center(
        child: Text('No matching users found', style: TextStyle(color: Colors.grey)),
      );
    }
    return ListView.builder(
      itemCount: _searchResults.length,
      itemBuilder: (_, i) {
        final u = _searchResults[i];
        return ListTile(
          leading: AvatarView(user: u),
          title: Text(u.name, style: const TextStyle(fontWeight: FontWeight.bold)),
          subtitle: Text(
            u.isFollowing ? '@${u.handle} · Following' : '@${u.handle}',
          ),
          trailing: const Icon(Icons.send_outlined),
          onTap: () => _openUserChat(u),
        );
      },
    );
  }

  Widget _body() {
    if (widget.chat.loading && widget.chat.inbox.isEmpty) {
      return const Center(child: CircularProgressIndicator());
    }
    if (widget.chat.error != null) {
      return ListView(
        children: [
          const SizedBox(height: 80),
          Icon(Icons.chat_bubble_outline, size: 64, color: Colors.grey[400]),
          const SizedBox(height: 8),
          Text(widget.chat.error!, textAlign: TextAlign.center),
          const SizedBox(height: 8),
          Center(
            child: FilledButton.tonal(
              onPressed: widget.chat.refreshInbox,
              child: const Text('Retry'),
            ),
          ),
        ],
      );
    }
    if (widget.chat.inbox.isEmpty) {
      return ListView(
        children: [
          const SizedBox(height: 80),
          Icon(Icons.chat_bubble_outline, size: 64, color: Colors.grey[400]),
          const SizedBox(height: 8),
          const Text(
            'No conversations yet. Search a handle above to start chatting!',
            textAlign: TextAlign.center,
          ),
        ],
      );
    }
    return ListView.builder(
      itemCount: widget.chat.inbox.length,
      itemBuilder: (_, i) => _ConvoTile(
        chat: widget.chat,
        item: widget.chat.inbox[i],
        onOpen: _openUserChat,
      ),
    );
  }
}

class _ConvoTile extends StatelessWidget {
  const _ConvoTile({
    required this.chat,
    required this.item,
    required this.onOpen,
  });
  final ChatState chat;
  final DMConversation item;
  final void Function(User partner) onOpen;

  @override
  Widget build(BuildContext context) {
    final u = item.user;
    return ListTile(
      leading: AvatarView(user: u),
      title: Text(u.name, style: const TextStyle(fontWeight: FontWeight.bold)),
      subtitle: Text('@${u.handle} · ${item.last.text}', maxLines: 1, overflow: TextOverflow.ellipsis),
      trailing: item.unread > 0
          ? CircleAvatar(
              minRadius: 10,
              backgroundColor: Colors.deepPurple,
              child: Text('${item.unread}', style: const TextStyle(fontSize: 12, color: Colors.white)),
            )
          : null,
      onTap: () => onOpen(u),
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

  void _onChatChange() {
    if (mounted) setState(() {});
    _scrollDown();
  }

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
      if (mounted) setState(() {});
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
    final p = widget.chat.activePartner ?? widget.partner;
    return Scaffold(
      appBar: AppBar(
        title: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(p.name),
            Text('@${p.handle}', style: const TextStyle(fontSize: 12, color: Colors.grey)),
          ],
        ),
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
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 6),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _ctrl,
                    minLines: 1,
                    maxLines: 4,
                    textInputAction: TextInputAction.send,
                    onChanged: (_) => setState(() {}),
                    onSubmitted: (_) => _send(),
                    decoration: InputDecoration(
                      hintText: 'Message @${p.handle}…',
                      border: OutlineInputBorder(
                        borderRadius: BorderRadius.circular(24),
                      ),
                      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                      isDense: true,
                    ),
                  ),
                ),
                const SizedBox(width: 6),
                IconButton(
                  icon: const Icon(Icons.send),
                  onPressed: _ctrl.text.trim().isEmpty ? null : _send,
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _bubble(DM m) {
    final mine = m.senderId != widget.partner.id;
    final scheme = Theme.of(context).colorScheme;
    return Align(
      alignment: mine ? Alignment.centerRight : Alignment.centerLeft,
      child: Padding(
        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 3),
        child: Container(
          padding: const EdgeInsets.all(10),
          constraints: const BoxConstraints(maxWidth: 280),
          decoration: BoxDecoration(
            color: mine ? scheme.primary : scheme.surfaceContainerHighest,
            borderRadius: BorderRadius.circular(16),
          ),
          child: Column(
            crossAxisAlignment:
                mine ? CrossAxisAlignment.end : CrossAxisAlignment.start,
            children: [
              Text(m.text,
                  style: TextStyle(
                      color: mine ? scheme.onPrimary : scheme.onSurface,
                      fontSize: 15)),
              const SizedBox(height: 2),
              Text(
                m.createdAt,
                style: TextStyle(
                    fontSize: 11,
                    color: (mine ? scheme.onPrimary : scheme.onSurface)
                        .withAlpha(150)),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _SearchSheet extends StatefulWidget {
  const _SearchSheet({required this.chat});
  final ChatState chat;

  @override
  State<_SearchSheet> createState() => _SearchSheetState();
}

class _SearchSheetState extends State<_SearchSheet> {
  final _ctrl = TextEditingController();
  List<User> _users = [];
  bool _loading = false;

  Future<void> _search(String q) async {
    final t = q.trim();
    if (t.isEmpty) {
      setState(() => _users = []);
      return;
    }
    setState(() => _loading = true);
    try {
      final res = await widget.chat.searchUsers(t);
      if (mounted) setState(() => _users = res);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: EdgeInsets.only(bottom: MediaQuery.of(context).viewInsets.bottom),
      child: SizedBox(
        height: 360,
        child: Column(
          children: [
            AppBar(title: const Text('Start a conversation')),
            Padding(
              padding: const EdgeInsets.all(8),
              child: TextField(
                controller: _ctrl,
                autofocus: true,
                onChanged: _search,
                decoration: const InputDecoration(
                  hintText: 'Type handle or name…',
                  prefixIcon: Icon(Icons.search),
                  border: OutlineInputBorder(),
                  isDense: true,
                ),
              ),
            ),
            if (_loading) const LinearProgressIndicator(),
            Expanded(
              child: _users.isEmpty
                  ? const Center(child: Text('Type a handle to find someone'))
                  : ListView.builder(
                      itemCount: _users.length,
                      itemBuilder: (_, i) => ListTile(
                        leading: AvatarView(user: _users[i]),
                        title: Text(_users[i].name,
                            style: const TextStyle(fontWeight: FontWeight.bold)),
                        subtitle: Text('@${_users[i].handle}'),
                        onTap: () => Navigator.pop(context, _users[i]),
                      ),
                    ),
            ),
          ],
        ),
      ),
    );
  }
}
