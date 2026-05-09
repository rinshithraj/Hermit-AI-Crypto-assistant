import 'package:flutter/material.dart';
import 'package:flutter_markdown/flutter_markdown.dart';
import '../models/message.dart';
import '../theme/app_theme.dart';

class MessageBubble extends StatelessWidget {
  final Message message;

  const MessageBubble({super.key, required this.message});

  @override
  Widget build(BuildContext context) {
    final isUser = message.role == 'user';

    return Row(
      mainAxisAlignment: isUser ? MainAxisAlignment.end : MainAxisAlignment.start,
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        if (!isUser) ...[
          _avatar('H', AppTheme.accent, AppTheme.bgSidebar),
          const SizedBox(width: 12),
        ],
        Flexible(
          child: Container(
            constraints: const BoxConstraints(maxWidth: 600),
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: isUser ? AppTheme.surface : AppTheme.bgMain,
              border: Border.all(color: isUser ? AppTheme.accent.withOpacity(0.3) : AppTheme.surface),
              borderRadius: BorderRadius.circular(16),
            ),
            child: MarkdownBody(
              data: message.content,
              styleSheet: MarkdownStyleSheet(
                p: const TextStyle(color: AppTheme.textMain, fontSize: 15, height: 1.6),
                code: const TextStyle(color: AppTheme.accent, backgroundColor: AppTheme.surface, fontFamily: 'monospace'),
                codeblockDecoration: BoxDecoration(color: AppTheme.surface, borderRadius: BorderRadius.circular(8)),
                a: const TextStyle(color: AppTheme.accent),
              ),
            ),
          ),
        ),
        if (isUser) ...[
          const SizedBox(width: 12),
          _avatar('R', const Color(0xFF555555), AppTheme.textMain),
        ],
      ],
    );
  }

  Widget _avatar(String letter, Color bg, Color fg) {
    return Container(
      width: 36,
      height: 36,
      decoration: BoxDecoration(color: bg, borderRadius: BorderRadius.circular(18)),
      alignment: Alignment.center,
      child: Text(letter, style: TextStyle(color: fg, fontWeight: FontWeight.bold, fontSize: 14)),
    );
  }
}
