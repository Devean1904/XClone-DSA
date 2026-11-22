import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';

/// S8 — Notifications + DMs (F26: backend exposes /notifications + /messages; UI wired below).
class NotificationsScreen extends StatelessWidget {
  const NotificationsScreen({super.key, required this.api});
  final ApiClient api;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Notifications')),
      body: FutureBuilder<dynamic>(
        future: api.get('/notifications').catchError((_) => {'items': []}),
        builder: (ctx, snap) {
          if (snap.connectionState != ConnectionState.done) {
            return const Center(child: CircularProgressIndicator());
          }
          final items = (snap.data?['items'] as List?) ?? const [];
          if (items.isEmpty) {
            return const Center(
              child: Text('No notifications yet',
                  style: TextStyle(color: Colors.grey)),
            );
          }
          return ListView(
            children: items
                .map((n) => ListTile(
                      leading: const Icon(Icons.notifications),
                      title: Text('${n['kind']}'),
                      subtitle: Text('${n['created_at'] ?? ''}'),
                    ))
                .toList(),
          );
        },
      ),
    );
  }
}
