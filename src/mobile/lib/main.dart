import 'package:material_ui/material_ui.dart';

import 'api/api_client.dart';
import 'screens/auth_screen.dart';
import 'screens/compose_screen.dart';
import 'screens/home_screen.dart';
import 'screens/messages_screen.dart';
import 'screens/notifications_screen.dart';
import 'screens/profile_screen.dart';
import 'screens/search_screen.dart';
import 'screens/settings_screen.dart';
import 'screens/trending_screen.dart';
import 'screens/who_to_follow_screen.dart';
import 'state/auth_state.dart';
import 'state/chat_state.dart';
import 'state/feed_state.dart';

import 'models/models.dart';

void main() {
  final api = ApiClient();
  runApp(XCloneApp(api: api));
}

class XCloneApp extends StatefulWidget {
  const XCloneApp({super.key, required this.api});
  final ApiClient api;

  @override
  State<XCloneApp> createState() => _XCloneAppState();
}

class _XCloneAppState extends State<XCloneApp> {
  late final AuthState _auth = AuthState(widget.api);
  late final FeedState _feed = FeedState(widget.api);
  late final ChatState _chat = ChatState(widget.api);
  int _tab = 0;

  @override
  void initState() {
    super.initState();
    _auth.addListener(_onAuth);
  }

  void _onAuth() {
    if (_auth.isLoggedIn) {
      _feed.refresh();
      _chat.refreshInbox();
    }
    setState(() {});
  }

  @override
  void dispose() {
    _auth.removeListener(_onAuth);
    super.dispose();
  }

  void _openProfile(int userId) {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => ProfileScreen(
          api: widget.api,
          auth: _auth,
          userId: userId,
        ),
      ),
    );
  }

  void _openChat(User user) {
    _chat.activePartner = user;
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => ChatThreadScreen(chat: _chat, partner: user),
      ),
    );
  }

  void _compose() {
    Navigator.of(context).push(
      MaterialPageRoute(
        builder: (_) => ComposeScreen(
          api: widget.api,
          onPosted: _feed.refresh,
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'XClone-DSA',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.deepPurple),
        useMaterial3: true,
      ),
      home: !_auth.isLoggedIn
          ? AuthScreen(auth: _auth)
          : Scaffold(
              body:               IndexedStack(
                index: _tab,
                children: [
                  HomeScreen(
                    feed: _feed,
                    onOpenProfile: _openProfile,
                    onCompose: _compose,
                  ),
                  MessagesScreen(
                    chat: _chat,
                    authUserId: _auth.me?.id ?? 0,
                    onOpenChat: _openChat,
                  ),
                  SearchScreen(api: widget.api, onOpenProfile: _openProfile),
                  const SizedBox.shrink(), // FAB slot for compose
                  TrendingScreen(api: widget.api),
                  WhoToFollowScreen(
                      api: widget.api, onOpenProfile: _openProfile),
                ],
              ),
              bottomNavigationBar: NavigationBar(
                selectedIndex: _tab,
                onDestinationSelected: (i) {
                  setState(() => _tab = i);
                },
                destinations: const [
                  NavigationDestination(icon: Icon(Icons.home), label: 'Home'),
                  NavigationDestination(icon: Icon(Icons.chat_bubble), label: 'Messages'),
                  NavigationDestination(
                      icon: Icon(Icons.edit_note), label: 'Compose'),
                  NavigationDestination(
                      icon: Icon(Icons.trending_up), label: 'Trending'),
                  NavigationDestination(
                      icon: Icon(Icons.person), label: 'Profile'),
                ],
              ),
              floatingActionButton: null,
              drawer: Drawer(
                child: ListView(
                  children: [
                    DrawerHeader(
                      child: Text(
                        _auth.me?.name ?? '',
                        style: Theme.of(context).textTheme.headlineSmall,
                      ),
                    ),
                    ListTile(
                      leading: const Icon(Icons.people),
                      title: const Text('Who to follow'),
                      onTap: () {
                        Navigator.pop(context);
                        setState(() => _tab = 4);
                      },
                    ),
                    ListTile(
                      leading: const Icon(Icons.notifications),
                      title: const Text('Notifications'),
                      onTap: () {
                        Navigator.pop(context);
                        Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (_) =>
                                NotificationsScreen(api: widget.api),
                          ),
                        );
                      },
                    ),
                    ListTile(
                      leading: const Icon(Icons.message_outlined),
                      title: const Text('Messages'),
                      onTap: () {
                        Navigator.pop(context);
                        setState(() => _tab = 1);
                      },
                    ),
                    ListTile(
                      leading: const Icon(Icons.settings),
                      title: const Text('Settings'),
                      onTap: () {
                        Navigator.pop(context);
                        Navigator.push(
                          context,
                          MaterialPageRoute(
                            builder: (_) => SettingsScreen(
                                api: widget.api, auth: _auth),
                          ),
                        );
                      },
                    ),
                    ListTile(
                      leading: const Icon(Icons.person),
                      title: const Text('My profile'),
                      onTap: () {
                        Navigator.pop(context);
                        if (_auth.me != null) {
                          _openProfile(_auth.me!.id);
                        }
                      },
                    ),
                  ],
                ),
              ),
            ),
    );
  }
}
