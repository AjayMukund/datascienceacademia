import 'dart:convert';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_inappwebview/flutter_inappwebview.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:youtube_player_flutter/youtube_player_flutter.dart';
import '../core/supabase.dart';
import '../core/theme.dart';
import '../models/course.dart';

/// Written lessons and quizzes are shown with the website's own lesson renderer
/// (student/app-lesson.html), so the app and the portal always show the same content.
const _lessonPage = 'https://datascienceacademia.in/student/app-lesson.html';

class LessonScreen extends StatefulWidget {
  final String lessonId;
  final String courseId;

  const LessonScreen({super.key, required this.lessonId, required this.courseId});

  @override
  State<LessonScreen> createState() => _LessonScreenState();
}

class _LessonScreenState extends State<LessonScreen>
    with TickerProviderStateMixin {
  YoutubePlayerController? _ytCtrl;
  late final YoutubePlayerController _dummyCtrl;

  List<Lesson> _allLessons = [];
  List<Module> _modules = [];
  Set<String> _completedIds = {};
  int _idx = 0;
  bool _markingDone = false;
  bool _loading = true;
  bool _playerError = false;

  // web lesson state
  bool _webLoading = true;
  bool _webError = false;
  Future<List<dynamic>>? _quizFuture;

  late final AnimationController _btnCtrl;
  late final Animation<double> _btnScale;

  Lesson get _lesson => _allLessons[_idx];
  bool get _isCompleted => _completedIds.contains(_lesson.id);
  bool get _isVideo => _lesson.youtubeId != null;

  Module? get _currentModule {
    for (final m in _modules) {
      if (m.lessons.any((l) => l.id == _lesson.id)) return m;
    }
    return null;
  }

  @override
  void initState() {
    super.initState();
    _dummyCtrl = YoutubePlayerController(initialVideoId: '');
    _btnCtrl = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 420),
    );
    _btnScale = TweenSequence<double>([
      TweenSequenceItem(tween: Tween(begin: 1.0, end: 0.92), weight: 25),
      TweenSequenceItem(tween: Tween(begin: 0.92, end: 1.06), weight: 45),
      TweenSequenceItem(tween: Tween(begin: 1.06, end: 1.0), weight: 30),
    ]).animate(CurvedAnimation(parent: _btnCtrl, curve: Curves.easeInOut));
    _load();
  }

  Future<void> _load() async {
    final uid = supabase.auth.currentUser?.id;
    if (uid == null) return;

    final results = await Future.wait<dynamic>([
      supabase
          .from('courses')
          .select('*,modules(*,lessons(*))')
          .eq('id', widget.courseId)
          .single(),
      supabase.from('progress').select('lesson_id').eq('user_id', uid),
    ]);

    final course = Course.fromJson(results[0] as Map<String, dynamic>);
    final doneIds =
        ((results[1] as List)).map((e) => e['lesson_id'] as String).toSet();
    final allLessons = course.allLessons;
    final idx = allLessons.indexWhere((l) => l.id == widget.lessonId);

    if (!mounted) return;
    setState(() {
      _allLessons = allLessons;
      _modules = course.modules;
      _completedIds = doneIds;
      _loading = false;
    });
    _show(idx >= 0 ? idx : 0);
  }

  /// Switch to another lesson in place (no new route, so Back still returns to the course).
  void _show(int idx) {
    _ytCtrl?.removeListener(_onControllerUpdate);
    _ytCtrl?.dispose();
    _ytCtrl = null;
    setState(() {
      _idx = idx;
      _playerError = false;
      _webLoading = true;
      _webError = false;
      _quizFuture = null;
    });
    final lesson = _allLessons[idx];
    final ytId = lesson.youtubeId;
    if (ytId != null) {
      final ctrl = YoutubePlayerController(
        initialVideoId: ytId,
        flags: const YoutubePlayerFlags(autoPlay: false, enableCaption: true),
      );
      ctrl.addListener(_onControllerUpdate);
      setState(() => _ytCtrl = ctrl);
    } else if (lesson.type == 'quiz') {
      // read with the student's own login (quiz questions are visible to enrolled students only)
      // (wrapped so the request runs once, starting now, while the page loads)
      final f = Future<List<dynamic>>(() async => await supabase
          .from('quiz_questions')
          .select('question,options,correct_index,explanation,code,order_index')
          .eq('lesson_id', lesson.id)
          .order('order_index'));
      f.ignore(); // errors are handled where it is awaited (_onWebLoaded)
      _quizFuture = f;
    }
  }

  String _webUrl(Lesson l) {
    if (l.type == 'quiz') return '$_lessonPage?quiz=1';
    final key = Uri.encodeQueryComponent(l.contentUrl ?? '');
    final mins = l.durationMins != null ? '&mins=${l.durationMins}' : '';
    return '$_lessonPage?key=$key$mins';
  }

  void _onControllerUpdate() {
    if (_ytCtrl == null || !mounted) return;
    final errorCode = _ytCtrl!.value.errorCode;
    if (errorCode != 0 && !_playerError) {
      _ytCtrl!.removeListener(_onControllerUpdate);
      _ytCtrl!.dispose();
      setState(() {
        _ytCtrl = null;
        _playerError = true;
      });
    }
  }

  Future<void> _onWebLoaded(InAppWebViewController c) async {
    final lesson = _lesson;
    if (lesson.type == 'quiz' && _quizFuture != null) {
      try {
        final qs = await _quizFuture!;
        if (!mounted || _lesson.id != lesson.id) return;
        await c.evaluateJavascript(
            source: 'renderQuiz(${jsonEncode(lesson.title)}, ${jsonEncode(qs)});');
      } catch (_) {
        await c.evaluateJavascript(
            source: "showMsg('Could not load the quiz. Check your internet connection and try again.');");
      }
    }
    if (mounted) setState(() => _webLoading = false);
  }

  Future<void> _markDone() async {
    if (_isCompleted || _markingDone) return;
    setState(() => _markingDone = true);
    _btnCtrl.forward(from: 0);

    final uid = supabase.auth.currentUser!.id;
    final lesson = _lesson;

    try {
      await supabase.from('progress').upsert(
        {'user_id': uid, 'lesson_id': lesson.id},
        onConflict: 'user_id,lesson_id',
      );
      final prog =
          await supabase.from('progress').select('lesson_id').eq('user_id', uid);
      final doneIds = (prog as List).map((e) => e['lesson_id'] as String).toSet();
      if (!mounted) return;
      setState(() {
        _markingDone = false;
        _completedIds = doneIds;
      });

      // Certificates are issued by an admin (database rule) after attendance and the project are confirmed —
      // the app must not claim one was issued.
      if (_allLessons.every((l) => doneIds.contains(l.id))) {
        _showSnack('Course complete! Your trainer will issue your certificate once attendance and the project are confirmed.');
        return;
      }
      _showSnack('Lesson marked as complete');

      if (_idx < _allLessons.length - 1) {
        await Future.delayed(const Duration(milliseconds: 700));
        if (mounted && _lesson.id == lesson.id) _show(_idx + 1);
      }
    } catch (_) {
      if (!mounted) return;
      setState(() => _markingDone = false);
      _showSnack('Could not save. Check your internet connection and try again.');
    }
  }

  void _showSnack(String msg) {
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(
      content:
          Text(msg, style: GoogleFonts.outfit(color: AppTheme.cream, fontSize: 13)),
      backgroundColor: AppTheme.surface,
      behavior: SnackBarBehavior.floating,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(10),
        side: const BorderSide(color: AppTheme.border),
      ),
    ));
  }

  @override
  void dispose() {
    _ytCtrl?.dispose();
    _dummyCtrl.dispose();
    _btnCtrl.dispose();
    SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp]);
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Scaffold(
        backgroundColor: AppTheme.bg,
        body: Center(
            child: CircularProgressIndicator(
                color: AppTheme.gold, strokeWidth: 2)),
      );
    }

    final lesson = _lesson;

    return YoutubePlayerBuilder(
      onExitFullScreen: () {
        SystemChrome.setPreferredOrientations([DeviceOrientation.portraitUp]);
      },
      player: _ytCtrl != null
          ? YoutubePlayer(
              controller: _ytCtrl!,
              showVideoProgressIndicator: true,
              progressIndicatorColor: AppTheme.gold,
              progressColors: const ProgressBarColors(
                playedColor: AppTheme.gold,
                handleColor: AppTheme.gold,
                bufferedColor: Color(0xFF4A4530),
                backgroundColor: Color(0xFF1E3A55),
              ),
            )
          : YoutubePlayer(controller: _dummyCtrl),
      builder: (ctx, ytWidget) {
        return Scaffold(
          backgroundColor: AppTheme.bg,
          appBar: AppBar(
            backgroundColor: AppTheme.bg,
            leading: IconButton(
              icon: const Icon(Icons.arrow_back_ios_new_rounded,
                  color: AppTheme.cream, size: 20),
              onPressed: () => context.canPop() ? context.pop() : context.go('/dashboard'),
            ),
            titleSpacing: 0,
            title: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                Text(
                  '${_currentModule?.title ?? ''}  ·  ${_idx + 1} of ${_allLessons.length}',
                  style: GoogleFonts.outfit(color: AppTheme.fog2, fontSize: 11),
                  overflow: TextOverflow.ellipsis,
                ),
                Text(
                  lesson.title,
                  style: GoogleFonts.outfit(
                      color: AppTheme.cream, fontSize: 15, fontWeight: FontWeight.w600),
                  overflow: TextOverflow.ellipsis,
                ),
              ],
            ),
            elevation: 0,
          ),
          body: Column(
            children: [
              _ProgressDots(
                lessons: _allLessons,
                currentIndex: _idx,
                completedIds: _completedIds,
              ),
              Expanded(child: _isVideo || _playerError ? _videoBody(lesson, ytWidget) : _webBody(lesson)),
              _bottomBar(),
            ],
          ),
        );
      },
    );
  }

  // ── Written lesson / quiz: the website's lesson page ─────────────────────
  Widget _webBody(Lesson lesson) {
    if (_webError) {
      return Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              const Icon(Icons.wifi_off_rounded, color: AppTheme.fog, size: 40),
              const SizedBox(height: 12),
              Text('Could not load this lesson.',
                  style: GoogleFonts.outfit(color: AppTheme.cream, fontSize: 15)),
              const SizedBox(height: 4),
              Text('Check your internet connection and try again.',
                  textAlign: TextAlign.center,
                  style: GoogleFonts.outfit(color: AppTheme.fog2, fontSize: 13)),
              const SizedBox(height: 16),
              OutlinedButton(
                onPressed: () => _show(_idx),
                style: OutlinedButton.styleFrom(
                  foregroundColor: AppTheme.gold,
                  side: const BorderSide(color: AppTheme.gold),
                ),
                child: Text('Try again', style: GoogleFonts.outfit()),
              ),
            ],
          ),
        ),
      );
    }
    return Stack(
      children: [
        InAppWebView(
          key: ValueKey('${lesson.id}-$_webError'),
          initialUrlRequest: URLRequest(url: WebUri(_webUrl(lesson))),
          initialSettings: InAppWebViewSettings(
            javaScriptEnabled: true,
            useShouldOverrideUrlLoading: true,
            supportZoom: false,
            transparentBackground: false,
            mediaPlaybackRequiresUserGesture: true,
          ),
          onLoadStop: (c, _) => _onWebLoaded(c),
          onReceivedError: (c, request, error) {
            if (request.isForMainFrame ?? false) {
              if (mounted) setState(() => _webError = true);
            }
          },
          shouldOverrideUrlLoading: (c, action) async {
            final url = action.request.url;
            if (url == null) return NavigationActionPolicy.CANCEL;
            final s = url.toString();
            if (s.startsWith(_lessonPage)) return NavigationActionPolicy.ALLOW;
            // Colab, practice files, "Go deeper" links: open outside the app
            await launchUrl(Uri.parse(s), mode: LaunchMode.externalApplication);
            return NavigationActionPolicy.CANCEL;
          },
        ),
        if (_webLoading)
          Container(
            color: const Color(0xFFF6F3EC),
            child: const Center(
              child: CircularProgressIndicator(color: AppTheme.gold, strokeWidth: 2),
            ),
          ),
      ],
    );
  }

  // ── Video lesson (YouTube) ───────────────────────────────────────────────
  Widget _videoBody(Lesson lesson, Widget ytWidget) {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          if (_ytCtrl != null)
            ytWidget
          else
            Container(
              height: 210,
              width: double.infinity,
              color: AppTheme.surface,
              child: Center(
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const Icon(Icons.play_circle_outline_rounded,
                        color: AppTheme.fog, size: 44),
                    const SizedBox(height: 10),
                    Text('Video unavailable for in-app playback.',
                        style: GoogleFonts.outfit(color: AppTheme.fog, fontSize: 13)),
                  ],
                ),
              ),
            ),
          Padding(
            padding: const EdgeInsets.all(20),
            child: Text(
              lesson.title,
              style: GoogleFonts.outfit(
                  color: AppTheme.cream, fontSize: 20, fontWeight: FontWeight.w600),
            ),
          ),
        ],
      ),
    );
  }

  // ── Bottom bar: previous · mark complete · next ──────────────────────────
  Widget _bottomBar() {
    final hasPrev = _idx > 0;
    final hasNext = _idx < _allLessons.length - 1;
    return Container(
      decoration: const BoxDecoration(
        color: AppTheme.bg,
        border: Border(top: BorderSide(color: AppTheme.border)),
      ),
      child: SafeArea(
        top: false,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
          child: Row(
            children: [
              _NavIcon(
                icon: Icons.chevron_left_rounded,
                tooltip: 'Previous lesson',
                enabled: hasPrev,
                onTap: () => _show(_idx - 1),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: AnimatedBuilder(
                  animation: _btnScale,
                  builder: (_, child) =>
                      Transform.scale(scale: _btnScale.value, child: child),
                  child: ElevatedButton(
                    onPressed: _isCompleted || _markingDone ? null : _markDone,
                    style: ElevatedButton.styleFrom(
                      minimumSize: const Size.fromHeight(46),
                      backgroundColor: _isCompleted ? AppTheme.surface : AppTheme.gold,
                      foregroundColor: _isCompleted ? AppTheme.teal : AppTheme.bg,
                      disabledBackgroundColor: AppTheme.surface,
                      disabledForegroundColor: _isCompleted ? AppTheme.teal : AppTheme.fog,
                      side: BorderSide(
                        color: _isCompleted
                            ? AppTheme.teal.withOpacity(0.4)
                            : Colors.transparent,
                      ),
                    ),
                    child: _markingDone
                        ? const SizedBox(
                            width: 18,
                            height: 18,
                            child: CircularProgressIndicator(
                                strokeWidth: 2, color: AppTheme.bg),
                          )
                        : Row(
                            mainAxisAlignment: MainAxisAlignment.center,
                            children: [
                              Icon(
                                _isCompleted
                                    ? Icons.check_circle_rounded
                                    : Icons.check_circle_outline_rounded,
                                size: 18,
                                color: _isCompleted ? AppTheme.teal : AppTheme.bg,
                              ),
                              const SizedBox(width: 8),
                              Text(
                                _isCompleted ? 'Completed' : 'Mark as Complete',
                                style: GoogleFonts.outfit(
                                    fontWeight: FontWeight.w600, fontSize: 15),
                              ),
                            ],
                          ),
                  ),
                ),
              ),
              const SizedBox(width: 10),
              _NavIcon(
                icon: Icons.chevron_right_rounded,
                tooltip: 'Next lesson',
                enabled: hasNext,
                onTap: () => _show(_idx + 1),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

// ── Progress dot strip ───────────────────────────────────────────────────────
class _ProgressDots extends StatelessWidget {
  final List<Lesson> lessons;
  final int currentIndex;
  final Set<String> completedIds;

  const _ProgressDots({
    required this.lessons,
    required this.currentIndex,
    required this.completedIds,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 22,
      color: AppTheme.bg,
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        padding: const EdgeInsets.symmetric(horizontal: 20),
        child: Row(
          children: List.generate(lessons.length, (i) {
            final isDone = completedIds.contains(lessons[i].id);
            final isCurrent = i == currentIndex;
            return AnimatedContainer(
              duration: const Duration(milliseconds: 300),
              curve: Curves.easeInOut,
              margin: const EdgeInsets.symmetric(horizontal: 2.5),
              width: isCurrent ? 22 : 7,
              height: 7,
              decoration: BoxDecoration(
                borderRadius: BorderRadius.circular(4),
                color: isCurrent
                    ? AppTheme.gold
                    : isDone
                        ? AppTheme.teal.withOpacity(0.7)
                        : AppTheme.border,
              ),
            );
          }),
        ),
      ),
    );
  }
}

// ── Previous / next button ───────────────────────────────────────────────────
class _NavIcon extends StatelessWidget {
  final IconData icon;
  final String tooltip;
  final bool enabled;
  final VoidCallback onTap;

  const _NavIcon({
    required this.icon,
    required this.tooltip,
    required this.enabled,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Tooltip(
      message: tooltip,
      child: InkWell(
        onTap: enabled ? onTap : null,
        borderRadius: BorderRadius.circular(10),
        child: Container(
          width: 46,
          height: 46,
          decoration: BoxDecoration(
            color: AppTheme.surface,
            borderRadius: BorderRadius.circular(10),
            border: Border.all(
                color: enabled ? AppTheme.border : AppTheme.border.withOpacity(0.3)),
          ),
          child: Icon(icon,
              size: 24,
              color: enabled ? AppTheme.cream : AppTheme.fog2.withOpacity(0.35)),
        ),
      ),
    );
  }
}
