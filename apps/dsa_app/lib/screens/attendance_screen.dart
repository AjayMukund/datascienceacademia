import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';
import 'package:supabase_flutter/supabase_flutter.dart';
import '../core/supabase.dart';
import '../core/theme.dart';
import '../providers/courses_provider.dart';

/// Attendance — same database functions as the website's student/attendance.html:
///   join_batch(p_code), mark_attendance(p_code), my_attendance()
/// A session counts once its check-in has closed (or once you are marked), and only from the day you joined.
class AttendanceScreen extends ConsumerStatefulWidget {
  const AttendanceScreen({super.key});

  @override
  ConsumerState<AttendanceScreen> createState() => _AttendanceScreenState();
}

class _Batch {
  final String name;
  final int minPct;
  final String joinedDay; // yyyy-MM-dd (IST)
  final List<Map<String, dynamic>> sessions = [];
  _Batch(this.name, this.minPct, this.joinedDay);
}

class _AttendanceScreenState extends ConsumerState<AttendanceScreen> {
  final _codeCtrl = TextEditingController();
  final _joinCtrl = TextEditingController();
  bool _loading = true;
  bool _busy = false;
  String? _loadError;
  List<_Batch> _batches = [];
  String? _msg;
  bool _msgOk = true;

  static String _istDay(DateTime t) =>
      DateFormat('yyyy-MM-dd').format(t.toUtc().add(const Duration(hours: 5, minutes: 30)));

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _codeCtrl.dispose();
    _joinCtrl.dispose();
    super.dispose();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _loadError = null;
    });
    try {
      final res = await supabase.rpc('my_attendance');
      final rows = (res as List).cast<Map<String, dynamic>>();
      final byId = <String, _Batch>{};
      for (final r in rows) {
        final id = r['batch_id'] as String;
        final b = byId.putIfAbsent(
          id,
          () => _Batch(
            (r['batch_name'] ?? '') as String,
            (r['min_attendance'] ?? 70) as int,
            _istDay(DateTime.parse(r['joined_at'] as String)),
          ),
        );
        if (r['day'] != null) b.sessions.add(r);
      }
      setState(() {
        _batches = byId.values.toList();
        _loading = false;
      });
    } catch (e) {
      setState(() {
        _loadError = 'Could not load attendance. Pull down to try again.';
        _loading = false;
      });
    }
  }

  Future<void> _call(String fn, TextEditingController ctrl) async {
    final code = ctrl.text.trim();
    if (code.isEmpty || _busy) return;
    FocusScope.of(context).unfocus();
    setState(() => _busy = true);
    try {
      final res = await supabase.rpc(fn, params: {'p_code': code});
      final map = Map<String, dynamic>.from(res as Map);
      final ok = map['ok'] == true;
      setState(() {
        _msg = (map['msg'] ?? '') as String;
        _msgOk = ok;
      });
      if (ok) {
        ctrl.clear();
        HapticFeedback.lightImpact();
        if (fn == 'join_batch') {
          // join_batch also enrols the student in the batch's course: refresh course lists
          ref.invalidate(enrolledCourseIdsProvider);
          ref.invalidate(enrolledCoursesProvider);
          ref.invalidate(courseDetailProvider);
        }
        await _load();
      }
    } on PostgrestException catch (e) {
      setState(() {
        _msg = e.message;
        _msgOk = false;
      });
    } catch (_) {
      setState(() {
        _msg = 'Something went wrong. Check your connection and try again.';
        _msgOk = false;
      });
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  // ── UI ──────────────────────────────────────────────────────────────────────
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppTheme.bg,
      body: SafeArea(
        child: RefreshIndicator(
          color: AppTheme.gold,
          backgroundColor: AppTheme.surface,
          onRefresh: _load,
          child: ListView(
            physics: const AlwaysScrollableScrollPhysics(),
            padding: const EdgeInsets.fromLTRB(22, 24, 22, 32),
            children: [
              Text('Attendance',
                  style: GoogleFonts.outfit(
                      color: AppTheme.cream, fontSize: 26, fontWeight: FontWeight.w600)),
              const SizedBox(height: 4),
              Text('Mark yourself present in each live session',
                  style: GoogleFonts.outfit(color: AppTheme.fog, fontSize: 13)),
              const SizedBox(height: 20),
              if (_loading)
                const Padding(
                  padding: EdgeInsets.only(top: 60),
                  child: Center(
                      child: CircularProgressIndicator(color: AppTheme.gold, strokeWidth: 2)),
                )
              else if (_loadError != null)
                _note(_loadError!, false)
              else ...[
                if (_batches.isNotEmpty) _checkInCard(),
                if (_msg != null) ...[const SizedBox(height: 12), _note(_msg!, _msgOk)],
                for (final b in _batches) ...[const SizedBox(height: 16), _batchCard(b)],
                const SizedBox(height: 16),
                _joinCard(),
              ],
            ],
          ),
        ),
      ),
    );
  }

  Widget _card({required String title, required List<Widget> children}) => Container(
        padding: const EdgeInsets.all(18),
        decoration: BoxDecoration(
          color: AppTheme.surface,
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: AppTheme.border),
        ),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(title.toUpperCase(),
                style: GoogleFonts.outfit(
                    color: AppTheme.gold, fontSize: 11, fontWeight: FontWeight.w600, letterSpacing: 1.6)),
            const SizedBox(height: 12),
            ...children,
          ],
        ),
      );

  Widget _codeField(TextEditingController ctrl, String hint, int maxLen) => TextField(
        controller: ctrl,
        maxLength: maxLen,
        textCapitalization: TextCapitalization.characters,
        autocorrect: false,
        enableSuggestions: false,
        style: GoogleFonts.firaCode(color: AppTheme.cream, fontSize: 18, letterSpacing: 4),
        decoration: InputDecoration(hintText: hint, counterText: ''),
      );

  Widget _checkInCard() {
    final today = _istDay(DateTime.now());
    final now = DateTime.now().toUtc();
    final openNow = _batches.expand((b) => b.sessions).any((s) =>
        s['day'] == today &&
        s['present'] != true &&
        now.isAfter(DateTime.parse(s['open_from'] as String)) &&
        now.isBefore(DateTime.parse(s['open_until'] as String)));
    return _card(title: "Today's check-in", children: [
      if (openNow)
        Padding(
          padding: const EdgeInsets.only(bottom: 12),
          child: Row(children: [
            Container(
                width: 9,
                height: 9,
                decoration: const BoxDecoration(color: AppTheme.teal, shape: BoxShape.circle)),
            const SizedBox(width: 8),
            Text('Check-in is open now',
                style: GoogleFonts.outfit(color: AppTheme.teal, fontSize: 13, fontWeight: FontWeight.w600)),
          ]),
        ),
      _codeField(_codeCtrl, 'CODE', 8),
      const SizedBox(height: 12),
      ElevatedButton(
        onPressed: _busy ? null : () => _call('mark_attendance', _codeCtrl),
        child: Text(_busy ? 'Checking…' : 'Mark me present'),
      ),
      const SizedBox(height: 10),
      Text(
        'Your trainer announces a short code during each live session. Enter it while check-in is open '
        '(usually 7:30 – 8:45 PM). Missed it but attended? Message your trainer.',
        style: GoogleFonts.outfit(color: AppTheme.fog2, fontSize: 12, height: 1.5),
      ),
    ]);
  }

  Widget _batchCard(_Batch b) {
    final now = DateTime.now().toUtc();
    bool closed(Map<String, dynamic> s) => now.isAfter(DateTime.parse(s['open_until'] as String));
    final visible = b.sessions
        .where((s) => s['present'] == true || (s['day'] as String).compareTo(b.joinedDay) >= 0)
        .toList();
    final counted = visible.where((s) => s['present'] == true || closed(s)).toList();
    final present = counted.where((s) => s['present'] == true).length;
    final int? pct = counted.isEmpty ? null : (present * 100 / counted.length).round();
    final ok = pct == null || pct >= b.minPct;
    final col = ok ? AppTheme.teal : const Color(0xFFFF8A80);

    return _card(title: 'Your batch', children: [
      Text(b.name,
          style: GoogleFonts.outfit(color: AppTheme.cream, fontSize: 17, fontWeight: FontWeight.w600)),
      const SizedBox(height: 10),
      Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
        Text(pct == null ? '—' : '$pct%',
            style: GoogleFonts.outfit(color: col, fontSize: 30, fontWeight: FontWeight.w700, height: 1)),
        const SizedBox(width: 8),
        Text('$present of ${counted.length} sessions',
            style: GoogleFonts.outfit(color: AppTheme.fog, fontSize: 12)),
      ]),
      const SizedBox(height: 10),
      LayoutBuilder(builder: (ctx, c) {
        final w = c.maxWidth;
        return SizedBox(
          height: 14,
          child: Stack(children: [
            Positioned(
              left: 0,
              right: 0,
              top: 3,
              height: 8,
              child: Container(
                  decoration: BoxDecoration(
                      color: AppTheme.border, borderRadius: BorderRadius.circular(8))),
            ),
            Positioned(
              left: 0,
              top: 3,
              height: 8,
              width: w * (pct ?? 0) / 100,
              child: Container(
                  decoration: BoxDecoration(color: col, borderRadius: BorderRadius.circular(8))),
            ),
            Positioned(
              left: (w * b.minPct / 100) - 1,
              top: 0,
              bottom: 0,
              width: 2,
              child: Container(color: AppTheme.cream.withOpacity(0.6)),
            ),
          ]),
        );
      }),
      const SizedBox(height: 10),
      Text(
        'You need at least ${b.minPct}% attendance to receive your certificate.'
        '${pct != null && !ok ? ' You are below it right now — attend the next sessions to catch up.' : ''}',
        style: GoogleFonts.outfit(color: AppTheme.fog2, fontSize: 12, height: 1.5),
      ),
      const SizedBox(height: 12),
      if (visible.isEmpty)
        Text('No sessions yet. Your first check-in appears here after the first live class.',
            style: GoogleFonts.outfit(color: AppTheme.fog2, fontSize: 12))
      else
        Wrap(
          spacing: 6,
          runSpacing: 6,
          children: [
            for (final s in visible.reversed.take(30).toList().reversed) _dayChip(s, closed(s)),
          ],
        ),
      const SizedBox(height: 14),
      OutlinedButton.icon(
        style: OutlinedButton.styleFrom(
          foregroundColor: AppTheme.gold,
          side: BorderSide(color: AppTheme.gold.withOpacity(0.6)),
          minimumSize: const Size(double.infinity, 46),
          shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
        ),
        onPressed: () => context.push('/materials'),
        icon: const Icon(Icons.folder_open_rounded, size: 18),
        label: Text('Notebooks & slides', style: GoogleFonts.outfit(fontWeight: FontWeight.w600)),
      ),
    ]);
  }

  Widget _dayChip(Map<String, dynamic> s, bool isClosed) {
    final present = s['present'] == true;
    final open = !present && !isClosed;
    final col = present ? AppTheme.teal : open ? AppTheme.fog : const Color(0xFFFF8A80);
    final day = DateFormat('d MMM').format(DateTime.parse(s['day'] as String));
    final label = present ? 'Present' : open ? 'Open' : 'Absent';
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 5),
      decoration: BoxDecoration(
        color: col.withOpacity(0.10),
        borderRadius: BorderRadius.circular(6),
        border: Border.all(color: col.withOpacity(0.45)),
      ),
      child: Text('$day · $label', style: GoogleFonts.firaCode(color: col, fontSize: 11)),
    );
  }

  Widget _joinCard() => _card(
        title: _batches.isEmpty ? 'Join your batch' : 'Join another batch',
        children: [
          _codeField(_joinCtrl, 'JOIN CODE', 24),
          const SizedBox(height: 12),
          OutlinedButton(
            style: OutlinedButton.styleFrom(
              foregroundColor: AppTheme.gold,
              side: BorderSide(color: AppTheme.gold.withOpacity(0.6)),
              minimumSize: const Size(double.infinity, 48),
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
            ),
            onPressed: _busy ? null : () => _call('join_batch', _joinCtrl),
            child: Text('Join batch', style: GoogleFonts.outfit(fontWeight: FontWeight.w600)),
          ),
          const SizedBox(height: 10),
          Text(
            'Enter the join code from your welcome message. You only need to do this once; '
            'it also unlocks your course materials.',
            style: GoogleFonts.outfit(color: AppTheme.fog2, fontSize: 12, height: 1.5),
          ),
        ],
      );

  Widget _note(String text, bool ok) {
    final col = ok ? AppTheme.teal : const Color(0xFFFF8A80);
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 12),
      decoration: BoxDecoration(
        color: col.withOpacity(0.08),
        borderRadius: BorderRadius.circular(10),
        border: Border.all(color: col.withOpacity(0.4)),
      ),
      child: Text(text, style: GoogleFonts.outfit(color: col, fontSize: 13, height: 1.4)),
    );
  }
}
