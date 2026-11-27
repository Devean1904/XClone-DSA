import 'package:material_ui/material_ui.dart';

import '../api/api_client.dart';
import '../config/base_url.dart';
import '../state/auth_state.dart';

/// S9 — Settings/About (minimal).
class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key, required this.api, required this.auth, this.isDark = true, this.onToggleTheme});
  final ApiClient api;
  final AuthState auth;
  final bool isDark;
  final ValueChanged<bool>? onToggleTheme;

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  String _health = '…';

  @override
  void initState() {
    super.initState();
    _ping();
  }

  Future<void> _ping() async {
    try {
      final body = await widget.api.get('/health');
      setState(() => _health =
          'OK · schema v${body['schema_version'] ?? '?'}');
    } catch (e) {
      setState(() => _health = 'unreachable');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Settings')),
      body: ListView(
        children: [
          ListTile(
            leading: const Icon(Icons.dns),
            title: const Text('Server'),
            subtitle: Text('${BaseUrl.value} · $_health'),
            trailing: IconButton(
              icon: const Icon(Icons.refresh),
              onPressed: _ping,
            ),
          ),
          ListTile(
            leading: const Icon(Icons.brightness_6),
            title: const Text('Theme'),
            trailing: Switch(
              value: widget.isDark,
              onChanged: widget.onToggleTheme == null
                  ? null
                  : (v) => widget.onToggleTheme!(v),
            ),
          ),
          const ListTile(
            leading: Icon(Icons.info_outline),
            title: Text('App version'),
            subtitle: Text('XClone-DSA 0.1.0'),
          ),
          const ListTile(
            leading: Icon(Icons.school),
            title: Text('About'),
            subtitle: Text('DSA demo: Queue · Stack · Tree · Graph'),
          ),
          const Divider(),
          ListTile(
            leading: const Icon(Icons.logout, color: Colors.red),
            title: const Text('Log out', style: TextStyle(color: Colors.red)),
            onTap: () => widget.auth.logout(),
          ),
        ],
      ),
    );
  }
}
