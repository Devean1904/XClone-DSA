import 'package:material_ui/material_ui.dart';

import '../state/auth_state.dart';

/// S1 — Auth (signup/login).
class AuthScreen extends StatefulWidget {
  const AuthScreen({super.key, required this.auth});
  final AuthState auth;

  @override
  State<AuthScreen> createState() => _AuthScreenState();
}

class _AuthScreenState extends State<AuthScreen> {
  final _handle = TextEditingController();
  final _name = TextEditingController();
  final _password = TextEditingController();
  bool _signupMode = false;
  bool _busy = false;
  String? _error;

  Future<void> _submit() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      if (_signupMode) {
        await widget.auth.signup(_handle.text.trim(), _name.text.trim(), _password.text);
      } else {
        await widget.auth.login(_handle.text.trim(), _password.text);
      }
    } catch (e) {
      setState(() => _error = e.toString().replaceFirst('ApiException', ''));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(24),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              const Icon(Icons.forum, size: 64, color: Colors.deepPurple),
              const SizedBox(height: 8),
              Text('XClone-DSA',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.headlineMedium),
              const SizedBox(height: 24),
              TextField(
                controller: _handle,
                decoration: const InputDecoration(labelText: 'Handle', border: OutlineInputBorder()),
              ),
              if (_signupMode) ...[
                const SizedBox(height: 12),
                TextField(
                  controller: _name,
                  decoration: const InputDecoration(labelText: 'Name', border: OutlineInputBorder()),
                ),
              ],
              const SizedBox(height: 12),
              TextField(
                controller: _password,
                obscureText: true,
                decoration: const InputDecoration(labelText: 'Password', border: OutlineInputBorder()),
              ),
              if (_error != null) ...[
                const SizedBox(height: 12),
                Text(_error!, style: const TextStyle(color: Colors.red)),
              ],
              const SizedBox(height: 20),
              FilledButton(
                onPressed: _busy ? null : _submit,
                child: _busy
                    ? const CircularProgressIndicator()
                    : Text(_signupMode ? 'Sign up' : 'Log in'),
              ),
              TextButton(
                onPressed: () => setState(() => _signupMode = !_signupMode),
                child: Text(_signupMode
                    ? 'Have an account? Log in'
                    : 'New here? Create account'),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
