import 'package:flutter/material.dart';
import 'ui/home_screen.dart';
import 'theme/app_theme.dart';

class HermitApp extends StatelessWidget {
  const HermitApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Hermit AI',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.darkTheme,
      home: const HomeScreen(),
    );
  }
}
