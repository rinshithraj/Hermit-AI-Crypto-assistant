import 'package:flutter/material.dart';
import 'package:window_manager/window_manager.dart';
import '../models/message.dart';
import '../services/api_service.dart';
import '../theme/app_theme.dart';
import '../widgets/glowing_orb.dart';
import '../widgets/typing_indicator.dart';
import '../widgets/message_bubble.dart';
import '../widgets/wave_background.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final TextEditingController _inputCtrl = TextEditingController();
  final ScrollController _scrollCtrl = ScrollController();

  String? _currentSession;
  List<ChatSession> _sessions = [];
  List<Message> _messages = [];
  bool _isLoading = false;
  bool _showChat = false;
  final String _username = 'Rishit';

  @override
  void initState() {
    super.initState();
    _loadSessions();
  }

  @override
  void dispose() {
    _inputCtrl.dispose();
    _scrollCtrl.dispose();
    super.dispose();
  }

  Future<void> _loadSessions() async {
    try {
      final sessions = await ApiService.getSessions();
      print('Loaded ${sessions.length} sessions');
      if (sessions.isNotEmpty) {
        print('First session: ${sessions.first.title}');
      }
      if (mounted) setState(() => _sessions = sessions);
    } catch (e) {
      print('Error in _loadSessions: $e');
    }
  }

  Future<void> _loadSession(String id) async {
    try {
      final data = await ApiService.getSession(id);
      if (mounted) {
        setState(() {
          _currentSession = id;
          _messages = (data['messages'] as List?)
                  ?.map((m) => Message(role: m['role'] ?? 'user', content: m['content'] ?? ''))
                  .toList() ??
              [];
          _showChat = true;
        });
        _scrollToBottom();
      }
    } catch (e) {
      // Silently fail
    }
  }

  Future<void> _deleteSession(String id) async {
    try {
      await ApiService.deleteSession(id);
      if (_currentSession == id) {
        setState(() {
          _currentSession = null;
          _messages.clear();
          _showChat = false;
        });
      }
      _loadSessions();
    } catch (e) {
      // Silently fail
    }
  }

  Future<void> _sendMessage() async {
    final text = _inputCtrl.text.trim();
    if (text.isEmpty || _isLoading) return;

    setState(() {
      _messages.add(Message(role: 'user', content: text));
      _isLoading = true;
      _showChat = true;
    });
    _inputCtrl.clear();
    _scrollToBottom();

    try {
      final res = await ApiService.sendMessage(text, sessionId: _currentSession);

      if (res['session_id'] != null && _currentSession == null) {
        _currentSession = res['session_id'];
        _loadSessions();
      }

      if (mounted) {
        setState(() {
          _messages.add(Message(role: 'ai', content: res['response'] ?? 'No response'));
          _isLoading = false;
        });
        _scrollToBottom();
      }
    } catch (e) {
      if (mounted) {
        setState(() {
          _messages.add(Message(role: 'ai', content: 'Error: $e'));
          _isLoading = false;
        });
      }
    }
  }

  void _newChat() {
    setState(() {
      _currentSession = null;
      _messages = [];
      _isLoading = false;
      _showChat = false;
    });
  }

  void _scrollToBottom() {
    Future.delayed(const Duration(milliseconds: 100), () {
      if (_scrollCtrl.hasClients) {
        _scrollCtrl.animateTo(
          _scrollCtrl.position.maxScrollExtent,
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOut,
        );
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Row(
        children: [
          _buildSidebar(),
          Expanded(child: _showChat ? _buildChatView() : _buildMainContent()),
        ],
      ),
    );
  }

  Widget _buildSidebar() {
    return Container(
      width: 260,
      color: AppTheme.bgSidebar,
      padding: const EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          // Logo
          Row(
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(10),
                child: Image.asset(
                  'assets/images/hermit-logo.png',
                  width: 38,
                  height: 38,
                  fit: BoxFit.cover,
                  errorBuilder: (context, error, stackTrace) {
                    return Container(
                      width: 38,
                      height: 38,
                      decoration: BoxDecoration(
                        color: AppTheme.surface,
                        borderRadius: BorderRadius.circular(10),
                        boxShadow: [BoxShadow(color: Colors.white.withOpacity(0.1), blurRadius: 10)],
                      ),
                      alignment: Alignment.center,
                      child: const Text('H', style: TextStyle(color: AppTheme.accent, fontWeight: FontWeight.bold, fontSize: 18)),
                    );
                  },
                ),
              ),
              const SizedBox(width: 12),
              const Text('HERMIT AI', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 18, letterSpacing: 1)),
            ],
          ),
          const SizedBox(height: 40),

          // New Chat Button
          _sidebarButton(Icons.add, 'New Chat', _newChat),
          const SizedBox(height: 5),

          // Search Button
          _sidebarButton(Icons.search, 'Search Chats', null),

          const SizedBox(height: 20),
          const Text('Recent Chats', style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600, color: AppTheme.textMuted)),
          const SizedBox(height: 10),

          // Session List
          Expanded(
            child: ListView.builder(
              itemCount: _sessions.length,
              itemBuilder: (context, i) {
                final s = _sessions[i];
                return ListTile(
                  title: Text(s.title, style: const TextStyle(color: AppTheme.textMain, fontSize: 13), maxLines: 1, overflow: TextOverflow.ellipsis),
                  trailing: IconButton(icon: const Icon(Icons.delete_outline, color: AppTheme.textMuted, size: 16), onPressed: () => _deleteSession(s.id)),
                  onTap: () => _loadSession(s.id),
                  contentPadding: const EdgeInsets.symmetric(horizontal: 8),
                  shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(8)),
                  dense: true,
                );
              },
            ),
          ),
        ],
      ),
    );
  }

  Widget _sidebarButton(IconData icon, String label, VoidCallback? onTap) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 15, vertical: 12),
        decoration: BoxDecoration(
          color: AppTheme.surface,
          borderRadius: BorderRadius.circular(8),
        ),
        child: Row(
          children: [
            Icon(icon, color: AppTheme.textMuted, size: 16),
            const SizedBox(width: 15),
            Text(label, style: const TextStyle(color: AppTheme.textMain, fontWeight: FontWeight.w600, fontSize: 14)),
          ],
        ),
      ),
    );
  }

  Widget _windowButton(IconData icon, VoidCallback onTap) {
    return GestureDetector(
      onTap: onTap,
      child: Container(
        width: 35,
        height: 35,
        margin: const EdgeInsets.only(left: 5),
        decoration: BoxDecoration(
          borderRadius: BorderRadius.circular(8),
          color: AppTheme.surface.withOpacity(0.5),
        ),
        alignment: Alignment.center,
        child: Icon(icon, color: AppTheme.accent, size: 18),
      ),
    );
  }

  Widget _buildMainContent() {
    return Stack(
      children: [
        // Wave Background
        const WaveBackground(),

        // Top Bar
        Positioned(
          top: 20,
          right: 20,
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: [
              _windowButton(Icons.minimize, () => windowManager.minimize()),
              _windowButton(Icons.crop_square, () => windowManager.isMaximized().then((v) => v ? windowManager.unmaximize() : windowManager.maximize())),
              _windowButton(Icons.close, () => windowManager.close()),
            ],
          ),
        ),

        // Center Area
        Center(
          child: Transform.translate(
            offset: const Offset(0, -50),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                const GlowingOrb(),
                const SizedBox(height: 30),
                const Text(
                  'Hey User! Ready to know about Crypto ?',
                  style: TextStyle(fontSize: 32, fontWeight: FontWeight.w700, color: AppTheme.textMain),
                ),
                const SizedBox(height: 10),
                const Text(
                  'Learn about cryptocurrency even if you are offline',
                  style: TextStyle(fontSize: 18, color: AppTheme.textMuted),
                ),
              ],
            ),
          ),
        ),

        // Input Box
        Positioned(
          bottom: 60,
          left: 0,
          right: 0,
          child: Center(
            child: Container(
              width: 600,
              constraints: const BoxConstraints(maxWidth: 800),
              height: 60,
              decoration: BoxDecoration(
                color: AppTheme.surface,
                borderRadius: BorderRadius.circular(30),
                boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.5), blurRadius: 30, offset: const Offset(0, 10))],
                border: Border.all(color: Colors.white.withOpacity(0.05)),
              ),
              padding: const EdgeInsets.symmetric(horizontal: 25, vertical: 8),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _inputCtrl,
                      style: const TextStyle(color: AppTheme.textMain, fontSize: 18),
                      decoration: const InputDecoration(
                        border: InputBorder.none,
                        hintText: 'Message Hermit AI...',
                        hintStyle: TextStyle(color: AppTheme.inputPlaceholder, fontSize: 18),
                      ),
                      onSubmitted: (_) => _sendMessage(),
                      maxLines: 1,
                    ),
                  ),
                  GestureDetector(
                    onTap: _sendMessage,
                    child: Container(
                      width: 45,
                      height: 45,
                      decoration: const BoxDecoration(
                        color: AppTheme.accent,
                        shape: BoxShape.circle,
                      ),
                      alignment: Alignment.center,
                      child: const Icon(Icons.send, color: Colors.black, size: 18),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ),
      ],
    );
  }

  Widget _buildChatView() {
    return Column(
      children: [
        // Header bar
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 20, 20, 10),
          child: Row(
            children: [
              IconButton(icon: const Icon(Icons.arrow_back, color: AppTheme.accent), onPressed: _newChat),
              const Text('Chat', style: TextStyle(color: AppTheme.textMain, fontWeight: FontWeight.w700, fontSize: 18)),
              const Spacer(),
              _windowButton(Icons.minimize, () => windowManager.minimize()),
              _windowButton(Icons.crop_square, () => windowManager.isMaximized().then((v) => v ? windowManager.unmaximize() : windowManager.maximize())),
              _windowButton(Icons.close, () => windowManager.close()),
            ],
          ),
        ),

        // Messages
        Expanded(
          child: ListView.builder(
            key: ValueKey(_currentSession ?? 'new'),
            controller: _scrollCtrl,
            padding: const EdgeInsets.symmetric(horizontal: 60, vertical: 20),
            itemCount: _messages.length + (_isLoading ? 1 : 0),
            itemBuilder: (context, i) {
              if (i == _messages.length) {
                return const Padding(padding: EdgeInsets.only(bottom: 20), child: TypingIndicator());
              }
              return Padding(padding: const EdgeInsets.only(bottom: 20), child: MessageBubble(message: _messages[i]));
            },
          ),
        ),

        // Input
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 10, 20, 30),
          child: Container(
            height: 60,
            decoration: BoxDecoration(
              color: AppTheme.surface,
              borderRadius: BorderRadius.circular(30),
              boxShadow: [BoxShadow(color: Colors.black.withOpacity(0.5), blurRadius: 30, offset: const Offset(0, 10))],
              border: Border.all(color: Colors.white.withOpacity(0.05)),
            ),
            padding: const EdgeInsets.symmetric(horizontal: 25, vertical: 8),
            child: Row(
              children: [
                Expanded(
                  child: TextField(
                    controller: _inputCtrl,
                    style: const TextStyle(color: AppTheme.textMain, fontSize: 16),
                    decoration: const InputDecoration(
                      border: InputBorder.none,
                      hintText: 'Message Hermit AI...',
                      hintStyle: TextStyle(color: AppTheme.inputPlaceholder),
                    ),
                    onSubmitted: (_) => _sendMessage(),
                    maxLines: 1,
                  ),
                ),
                GestureDetector(
                  onTap: _sendMessage,
                  child: Container(
                    width: 45,
                    height: 45,
                    decoration: const BoxDecoration(color: AppTheme.accent, shape: BoxShape.circle),
                    alignment: Alignment.center,
                    child: const Icon(Icons.send, color: Colors.black, size: 18),
                  ),
                ),
              ],
            ),
          ),
        ),
      ],
    );
  }
}
