import 'package:flutter/foundation.dart';

/// Base URL switchable among localhost / emulator / LAN (FR-053).
class BaseUrl {
  /// Override via --dart-define=BASE_URL=http://10.0.2.2:4000
  static const String fromDefine = String.fromEnvironment('BASE_URL');

  static String get value {
    if (fromDefine.isNotEmpty) return fromDefine;
    if (kIsWeb) return 'http://localhost:4000';
    // Android emulator reaches host via 10.0.2.2; others default localhost.
    return 'http://10.0.2.2:4000';
  }

  static Uri parse(String path) => Uri.parse('$value$path');
}
