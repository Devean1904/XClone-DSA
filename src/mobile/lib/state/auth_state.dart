import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/models.dart';

/// Auth state: JWT + current user (ChangeNotifier).
class AuthState extends ChangeNotifier {
  final ApiClient api;
  User? me;
  bool get isLoggedIn => token != null && me != null;
  String? get token => api.token;

  AuthState(this.api);

  Future<void> signup(String handle, String name, String password) async {
    final body = await api.post('/auth/signup', body: {
      'handle': handle,
      'name': name,
      'password': password,
    });
    _apply(body);
  }

  Future<void> login(String handle, String password) async {
    final body =
        await api.post('/auth/login', body: {'handle': handle, 'password': password});
    _apply(body);
  }

  void _apply(Map<String, dynamic> body) {
    api.token = body['token'] as String?;
    me = User.fromJson(body['user'] as Map<String, dynamic>);
    notifyListeners();
  }

  void logout() {
    api.token = null;
    me = null;
    notifyListeners();
  }

  void updateMe(User user) {
    me = user;
    notifyListeners();
  }
}
