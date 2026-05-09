import 'dart:convert';
import 'package:http/http.dart' as http;
import '../models/message.dart';

class ApiService {
  static const String baseUrl = 'http://127.0.0.1:8000/api';

  static Future<Map<String, dynamic>> sendMessage(String message, {String? sessionId}) async {
    try {
      final response = await http.post(
        Uri.parse('$baseUrl/chat'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({
          'message': message,
          'session_id': sessionId,
        }),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        throw Exception('Failed to send message: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  static Future<List<ChatSession>> getSessions() async {
    try {
      final response = await http.get(Uri.parse('$baseUrl/sessions'));

      if (response.statusCode == 200) {
        final List<dynamic> data = jsonDecode(response.body);
        print('Loaded sessions: ${data.length}');
        return data.map((json) => ChatSession.fromJson(json)).toList();
      }
      print('Failed to load sessions: ${response.statusCode}');
      return [];
    } catch (e) {
      print('Error loading sessions: $e');
      return [];
    }
  }

  static Future<Map<String, dynamic>> getSession(String sessionId) async {
    try {
      final response = await http.get(Uri.parse('$baseUrl/session/$sessionId'));

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      } else {
        throw Exception('Session not found');
      }
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  static Future<void> deleteSession(String sessionId) async {
    try {
      final response = await http.delete(Uri.parse('$baseUrl/session/$sessionId'));
      if (response.statusCode != 200) {
        throw Exception('Failed to delete session');
      }
    } catch (e) {
      throw Exception('Network error: $e');
    }
  }

  static Future<Map<String, dynamic>> searchCrypto(String query) async {
    try {
      final response = await http.get(
        Uri.parse('$baseUrl/crypto/search?q=$query'),
      );

      if (response.statusCode == 200) {
        return jsonDecode(response.body);
      }
      return {};
    } catch (e) {
      print('Error searching crypto: $e');
      return {};
    }
  }
}
