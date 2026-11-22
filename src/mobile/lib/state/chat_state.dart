import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/models.dart';

/// DM state: inbox + per-thread messages + active thread.
class ChatState extends ChangeNotifier {
  final ApiClient api;
  List<DMConversation> inbox = [];
  List<DM> thread = [];
  bool loading = false;
  String? error;
  User? activePartner;

  ChatState(this.api);

  Future<void> refreshInbox() async {
    loading = true;
    error = null;
    notifyListeners();
    try {
      final body = await api.get('/messages');
      final list = (body['conversations'] as List? ?? const [])
          .map((c) => DMConversation.fromJson(c as Map<String, dynamic>))
          .toList();
      inbox = list;
    } on ApiException catch (e) {
      error = e.detail;
    } catch (e) {
      error = e.toString();
    } finally {
      loading = false;
      notifyListeners();
    }
  }

  Future<void> openThread(User partner) async {
    activePartner = partner;
    thread = [];
    loading = true;
    error = null;
    notifyListeners();
    await refreshThread(partner.id);
  }

  Future<void> refreshThread(int partnerId) async {
    final body = await api.get('/messages/$partnerId');
    final list = (body['messages'] as List? ?? const [])
        .map((m) => DM.fromJson(m as Map<String, dynamic>))
        .toList();
    thread = list;
    await refreshInbox();
  }

  Future<void> send(int partnerId, String text) async {
    try {
      await api.post('/messages/$partnerId', body: {'text': text});
    } catch (e) {
      if (e is ApiException) rethrow;
      rethrow;
    }
    await refreshThread(partnerId);
    await refreshInbox();
  }

  Future<List<User>> searchUsers(String q) async {
    final body = await api.get('/search/users', query: {'q': q});
    return (body['users'] as List? ?? const [])
        .map((u) => User.fromJson(u as Map<String, dynamic>))
        .toList();
  }
}
