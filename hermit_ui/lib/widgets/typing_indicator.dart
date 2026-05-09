import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class TypingIndicator extends StatefulWidget {
  const TypingIndicator({super.key});

  @override
  State<TypingIndicator> createState() => _TypingIndicatorState();
}

class _TypingIndicatorState extends State<TypingIndicator> with TickerProviderStateMixin {
  late AnimationController _controller;
  int _activeDot = 0;

  @override
  void initState() {
    super.initState();
    _controller = AnimationController(duration: const Duration(milliseconds: 500), vsync: this)..repeat();
    _controller.addListener(() {
      final cycle = (_controller.value * 3).floor() % 3;
      if (cycle != _activeDot) setState(() => _activeDot = cycle);
    });
  }

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          width: 36, height: 36,
          decoration: BoxDecoration(color: AppTheme.accent, borderRadius: BorderRadius.circular(18)),
          alignment: Alignment.center,
          child: const Text('H', style: TextStyle(color: AppTheme.bgSidebar, fontWeight: FontWeight.bold)),
        ),
        const SizedBox(width: 12),
        Container(
          height: 40, padding: const EdgeInsets.symmetric(horizontal: 20),
          decoration: BoxDecoration(color: AppTheme.surface, borderRadius: BorderRadius.circular(20)),
          child: Row(
            mainAxisSize: MainAxisSize.min,
            children: List.generate(3, (i) => Padding(
              padding: const EdgeInsets.symmetric(horizontal: 3),
              child: AnimatedContainer(
                duration: const Duration(milliseconds: 200),
                width: 8, height: 8,
                decoration: BoxDecoration(
                  color: _activeDot == i ? AppTheme.accent : AppTheme.textMuted.withOpacity(0.3),
                  shape: BoxShape.circle,
                ),
              ),
            )),
          ),
        ),
      ],
    );
  }
}
