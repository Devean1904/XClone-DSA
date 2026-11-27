import 'dart:convert';

import 'package:http/http.dart' as http;
import 'package:http_parser/http_parser.dart' show MediaType;

import '../config/base_url.dart';

/// Single HTTP client: base URL + JWT attach + error mapping (CODING_STANDARDS §3).
class ApiException implements Exception {
  ApiException(this.status, this.detail, this.traceId);
  final int status;
  final String detail;
  final String? traceId;

  @override
  String toString() => 'ApiException($status): $detail';
}

class ApiClient {
  String? token;

  Map<String, String> get _headers => {
        'Content-Type': 'application/json',
        if (token != null) 'Authorization': 'Bearer $token',
      };

  Future<dynamic> get(String path, {Map<String, String>? query}) async {
    final uri = BaseUrl.parse(path).replace(queryParameters: query);
    try {
      final res = await http.get(uri, headers: _headers);
      return _handle(res);
    } on ApiException {
      rethrow;
    } catch (e) {
      throw ApiException(0, 'network error: $e', null);
    }
  }

  Future<dynamic> post(String path, {Object? body}) async {
    final uri = BaseUrl.parse(path);
    try {
      final res = await http.post(
        uri,
        headers: _headers,
        body: body == null ? null : jsonEncode(body),
      );
      return _handle(res);
    } on ApiException {
      rethrow;
    } catch (e) {
      throw ApiException(0, 'network error: $e', null);
    }
  }

  Future<dynamic> patch(String path, {Object? body}) async {
    final uri = BaseUrl.parse(path);
    try {
      final res = await http.patch(
        uri,
        headers: _headers,
        body: body == null ? null : jsonEncode(body),
      );
      return _handle(res);
    } on ApiException {
      rethrow;
    } catch (e) {
      throw ApiException(0, 'network error: $e', null);
    }
  }

  Future<dynamic> postMultipart(
    String path,
    List<int> bytes,
    String filename,
    String contentType,
  ) async {
    final uri = BaseUrl.parse(path);
    final req = http.MultipartRequest('POST', uri);
    if (token != null) req.headers['Authorization'] = 'Bearer $token';
    req.files.add(http.MultipartFile.fromBytes(
      'file',
      bytes,
      filename: filename,
      contentType: MediaType.parse(contentType),
    ));
    try {
      final streamed = await req.send();
      final res = await http.Response.fromStream(streamed);
      return _handle(res);
    } on ApiException {
      rethrow;
    } catch (e) {
      throw ApiException(0, 'network error: $e', null);
    }
  }

  dynamic _handle(http.Response res) {
    final traceId = res.headers['x-trace-id'];
    if (res.statusCode >= 200 && res.statusCode < 300) {
      if (res.body.isEmpty) return null;
      return jsonDecode(res.body);
    }
    String detail = 'error ${res.statusCode}';
    try {
      final body = jsonDecode(res.body);
      if (body is Map && body['detail'] != null) {
        detail = body['detail'].toString();
      }
    } catch (_) {}
    if (res.statusCode == 401) token = null;
    throw ApiException(res.statusCode, detail, traceId);
  }
}
