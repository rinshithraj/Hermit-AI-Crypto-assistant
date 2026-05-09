class Message {
  final String role;
  final String content;
  final Map<String, dynamic>? metadata;
  final DateTime timestamp;

  Message({
    required this.role,
    required this.content,
    this.metadata,
    DateTime? timestamp,
  }) : timestamp = timestamp ?? DateTime.now();
}

class ChatSession {
  final String id;
  final String title;
  final String updatedAt;
  final String? lastMessage;

  ChatSession({
    required this.id,
    required this.title,
    required this.updatedAt,
    this.lastMessage,
  });

  factory ChatSession.fromJson(Map<String, dynamic> json) {
    return ChatSession(
      id: json['session_id'] ?? json['id'] ?? '',
      title: json['title'] ?? 'Chat',
      updatedAt: json['updated_at'] ?? '',
      lastMessage: json['last_message'],
    );
  }
}
