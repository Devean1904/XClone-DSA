import 'package:flutter/foundation.dart';

import '../api/api_client.dart';
import '../models/models.dart';

/// Feed state: timeline + refresh.
class FeedState extends ChangeNotifier {
  final ApiClient api;
  List<Tweet> tweets = [];
  bool loading = false;
  String? error;

  FeedState(this.api);

  Future<void> refresh() async {
    loading = true;
    error = null;
    notifyListeners();
    try {
      final body = await api.get('/timeline', query: {'limit': '40'});
      final list = (body['tweets'] as List? ?? const [])
          .map((t) => Tweet.fromJson(t as Map<String, dynamic>))
          .toList();
      tweets = list;
    } on ApiException catch (e) {
      error = e.detail;
    } catch (e) {
      error = e.toString();
    } finally {
      loading = false;
      notifyListeners();
    }
  }
}
