import 'package:flutter/material.dart';
import '../theme/app_theme.dart';

class WaveBackground extends StatefulWidget {
  const WaveBackground({super.key});

  @override
  State<WaveBackground> createState() => _WaveBackgroundState();
}

class _WaveBackgroundState extends State<WaveBackground> with TickerProviderStateMixin {
  late AnimationController _wave1Ctrl;
  late AnimationController _wave2Ctrl;

  @override
  void initState() {
    super.initState();
    _wave1Ctrl = AnimationController(
      duration: const Duration(seconds: 20),
      vsync: this,
    )..repeat();
    _wave2Ctrl = AnimationController(
      duration: const Duration(seconds: 15),
      vsync: this,
    )..repeat();
  }

  @override
  void dispose() {
    _wave1Ctrl.dispose();
    _wave2Ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AnimatedBuilder(
      animation: Listenable.merge([_wave1Ctrl, _wave2Ctrl]),
      builder: (context, child) {
        return CustomPaint(
          painter: WavePainter(
            wave1Offset: _wave1Ctrl.value,
            wave2Offset: _wave2Ctrl.value,
          ),
          size: Size.infinite,
        );
      },
    );
  }
}

class WavePainter extends CustomPainter {
  final double wave1Offset;
  final double wave2Offset;

  WavePainter({required this.wave1Offset, required this.wave2Offset});

  @override
  void paint(Canvas canvas, Size size) {
    _drawWave(canvas, size, wave2Offset, AppTheme.accentHover.withOpacity(0.5));
    _drawWave(canvas, size, wave1Offset, AppTheme.accent.withOpacity(0.9));
  }

  void _drawWave(Canvas canvas, Size size, double offset, Color color) {
    final waveHeight = size.height * 0.5;
    final path = Path();
    
    path.moveTo(0, size.height);
    
    for (double x = 0; x <= size.width; x++) {
      final normalizedX = (x / size.width) + offset;
      final y = size.height - waveHeight +
          (waveHeight * 0.3 * (1 - (normalizedX % 1))) +
          (waveHeight * 0.15 * (1 - ((normalizedX + 0.5) % 1)));
      path.lineTo(x, y);
    }
    
    path.lineTo(size.width, size.height);
    path.close();

    canvas.drawPath(path, Paint()..color = color);
  }

  @override
  bool shouldRepaint(covariant CustomPainter oldDelegate) => true;
}
