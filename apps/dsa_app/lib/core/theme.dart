import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';

class AppTheme {
  static const bg      = Color(0xFF0B1B2C);
  static const surface = Color(0xFF10263D);
  static const border  = Color(0xFF1E3A55);
  static const gold    = Color(0xFFC9A970);
  static const teal    = Color(0xFF6FC2B8);
  static const cream   = Color(0xFFF6F3EC);
  static const fog     = Color(0xFFB9C2CC);
  static const fog2    = Color(0xFF93A0AD);

  static ThemeData get dark => ThemeData(
    brightness: Brightness.dark,
    scaffoldBackgroundColor: bg,
    colorScheme: const ColorScheme.dark(
      primary: gold,
      secondary: teal,
      surface: surface,
      onPrimary: bg,
      onSecondary: bg,
      onSurface: cream,
    ),
    textTheme: GoogleFonts.outfitTextTheme(ThemeData.dark().textTheme).copyWith(
      displaySmall: GoogleFonts.outfit(
        color: cream, fontSize: 28, fontWeight: FontWeight.w600, letterSpacing: -0.5,
      ),
      headlineMedium: GoogleFonts.outfit(
        color: cream, fontSize: 22, fontWeight: FontWeight.w600,
      ),
      headlineSmall: GoogleFonts.outfit(
        color: cream, fontSize: 18, fontWeight: FontWeight.w600,
      ),
      titleLarge: GoogleFonts.outfit(
        color: cream, fontSize: 16, fontWeight: FontWeight.w600,
      ),
      titleMedium: GoogleFonts.outfit(
        color: cream, fontSize: 14, fontWeight: FontWeight.w500,
      ),
      bodyLarge: GoogleFonts.outfit(color: fog, fontSize: 15),
      bodyMedium: GoogleFonts.outfit(color: fog, fontSize: 13),
      labelSmall: GoogleFonts.outfit(
        color: fog2, fontSize: 11, letterSpacing: 0.5,
      ),
    ),
    appBarTheme: AppBarTheme(
      backgroundColor: bg,
      elevation: 0,
      iconTheme: const IconThemeData(color: cream),
      titleTextStyle: GoogleFonts.outfit(
        color: cream, fontSize: 20, fontWeight: FontWeight.w600,
      ),
      surfaceTintColor: Colors.transparent,
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: surface,
      hintStyle: const TextStyle(color: Color(0xFF6B7F94)),
      labelStyle: const TextStyle(color: fog),
      contentPadding: const EdgeInsets.symmetric(horizontal: 16, vertical: 14),
      border: OutlineInputBorder(
        borderRadius: BorderRadius.circular(10),
        borderSide: const BorderSide(color: border),
      ),
      enabledBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(10),
        borderSide: const BorderSide(color: border),
      ),
      focusedBorder: OutlineInputBorder(
        borderRadius: BorderRadius.circular(10),
        borderSide: const BorderSide(color: gold, width: 1.5),
      ),
    ),
    elevatedButtonTheme: ElevatedButtonThemeData(
      style: ElevatedButton.styleFrom(
        backgroundColor: gold,
        foregroundColor: bg,
        minimumSize: const Size(double.infinity, 50),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
        textStyle: GoogleFonts.outfit(fontWeight: FontWeight.w600, fontSize: 15),
        elevation: 0,
      ),
    ),
    cardTheme: CardThemeData(
      color: surface,
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(14),
        side: const BorderSide(color: border),
      ),
      margin: EdgeInsets.zero,
    ),
    dividerTheme: const DividerThemeData(color: border, space: 1),
    bottomNavigationBarTheme: const BottomNavigationBarThemeData(
      backgroundColor: surface,
      selectedItemColor: gold,
      unselectedItemColor: fog2,
      elevation: 0,
      type: BottomNavigationBarType.fixed,
    ),
  );
}
