import 'package:flutter/material.dart';

class AppTheme {
  static const bgMain = Color(0xFF1e1e1e);
  static const bgSidebar = Color(0xFF050505);
  static const accent = Color(0xFFcddc39);
  static const accentHover = Color(0xFFb8c634);
  static const textMain = Color(0xFFFFFFFF);
  static const textMuted = Color(0xFFa0a0a0);
  static const surface = Color(0xFF333333);
  static const inputPlaceholder = Color(0xFF777777);

  static final darkTheme = ThemeData(
    brightness: Brightness.dark,
    scaffoldBackgroundColor: bgMain,
    primaryColor: accent,
    fontFamily: 'Segoe UI',
    colorScheme: const ColorScheme.dark(
      primary: accent,
      secondary: accent,
      surface: surface,
      background: bgMain,
    ),
    appBarTheme: const AppBarTheme(
      backgroundColor: bgMain,
      elevation: 0,
    ),
  );
}
