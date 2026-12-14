import 'package:flutter/material.dart';
import 'package:go_router/go_router.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart';
import 'package:url_launcher/url_launcher.dart';
import '../core/supabase.dart';
import '../core/theme.dart';

/// Batch materials — same data as the website's student/materials.html:
///   my_materials() lists the visible files of the student's batches; each download is a
///   short-lived signed link to the private "batch-materials" bucket, opened in the browser.
class MaterialsScreen extends StatefulWidget {
  const MaterialsScreen({super.key});

  @override
  State<MaterialsScreen> createState() => _MaterialsScreenState();
}

class _MaterialsScreenState extends State<MaterialsScreen> {
  bool _loading = true;
  String? _error;
  List<Map<String, dynamic>> _rows = [];
  String _kind = '';
  String? _busyId;

  static const _kindLabel = {'notebook': 'Notebook (.ipynb)', 'slides': 'Slides (PDF)', 'other': 'File'};

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });
    try {
      final res = await supabase.rpc('my_materials');
      setState(() {
        _rows = (res as List).cast<Map<String, dynamic>>();
        _loading = false;
      });
    } catch (_) {
      setState(() {
        _error = 'Could not load materials. Pull down to try again.';
        _loading = false;
      });
    }
  }

  Future<void> _download(Map<String, dynamic> r) async {
    setState(() => _busyId = r['id'] as String);
    try {
      final url = await supabase.storage
          .from('batch-materials')
          .createSignedUrl(r['file_path'] as String, 300);
      final name = Uri.encodeQueryComponent((r['file_name'] ?? 'file') as String);
      final uri = Uri.parse('$url${url.contains('?') ? '&' : '?'}download=$name');
      if (!await launchUrl(uri, mode: LaunchMode.externalApplication)) {
        _snack('Could not open the download. Try again.');
      }
    } catch (_) {
      _snack('Could not download. Check your connection and try again.');
    } finally {
      if (mounted) setState(() => _busyId = null);
    }
  }

  void _snack(String m) {
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(m)));
  }

  static String _size(dynamic b) {
    if (b == null) return '';
    final n = (b as num).toDouble();
    if (n < 1024) return '${n.toInt()} B';
    if (n < 1048576) return '${(n / 1024).round()} KB';
    return '${(n / 1048576).toStringAsFixed(1)} MB';
  }

  @override
  Widget build(BuildContext context) {
    final list = _rows.where((r) => _kind.isEmpty || r['kind'] == _kind).toList();
    return Scaffold(
      backgroundColor: AppTheme.bg,
      appBar: AppBar(
        backgroundColor: AppTheme.bg,
        elevation: 0,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back_rounded, color: AppTheme.cream),
          onPressed: () => context.canPop() ? context.pop() : context.go('/attendance'),
        ),
        title: Text('Materials',
            style: GoogleFonts.outfit(color: AppTheme.cream, fontSize: 20, fontWeight: FontWeight.w600)),
      ),
      body: RefreshIndicator(
        color: AppTheme.gold,
        backgroundColor: AppTheme.surface,
        onRefresh: _load,
        child: ListView(
          physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.fromLTRB(22, 8, 22, 32),
          children: [
            Text('Notebooks and slides shared by your trainer',
                style: GoogleFonts.outfit(color: AppTheme.fog, fontSize: 13)),
            const SizedBox(height: 16),
            if (_loading)
              const Padding(
                padding: EdgeInsets.only(top: 60),
                child: Center(child: CircularProgressIndicator(color: AppTheme.gold, strokeWidth: 2)),
              )
            else if (_error != null)
              _empty(_error!)
            else if (_rows.isEmpty)
              _empty('No materials yet. Your trainer\'s notebooks and slides appear here after each class. '
                  'Not in a batch yet? Join it on the Attendance tab with the code from your welcome message.')
            else ...[
              Wrap(spacing: 8, runSpacing: 8, children: [
                for (final k in const ['', 'notebook', 'slides', 'other'])
                  ChoiceChip(
                    label: Text(k.isEmpty ? 'All' : k == 'notebook' ? 'Notebooks' : k == 'slides' ? 'Slides' : 'Other'),
                    selected: _kind == k,
                    onSelected: (_) => setState(() => _kind = k),
                    selectedColor: AppTheme.gold,
                    backgroundColor: AppTheme.surface,
                    labelStyle: GoogleFonts.outfit(
                        color: _kind == k ? AppTheme.bg : AppTheme.fog, fontSize: 13, fontWeight: FontWeight.w500),
                    side: BorderSide(color: _kind == k ? AppTheme.gold : AppTheme.border),
                    showCheckmark: false,
                  ),
              ]),
              const SizedBox(height: 8),
              if (list.isEmpty) _empty('Nothing here yet.') else ..._grouped(list),
              const SizedBox(height: 18),
              Text(
                'Notebooks (.ipynb) open in Jupyter or VS Code on a computer, or in Google Colab '
                '(colab.research.google.com → File → Upload notebook). PDFs open in any PDF viewer.',
                style: GoogleFonts.outfit(color: AppTheme.fog2, fontSize: 12, height: 1.5),
              ),
            ],
          ],
        ),
      ),
    );
  }

  List<Widget> _grouped(List<Map<String, dynamic>> list) {
    final out = <Widget>[];
    String? lastBatch, lastLabel;
    for (final r in list) {
      final batch = (r['batch_name'] ?? '') as String;
      if (batch != lastBatch) {
        out.add(Padding(
          padding: const EdgeInsets.only(top: 16, bottom: 2),
          child: Text(batch,
              style: GoogleFonts.outfit(color: AppTheme.cream, fontSize: 17, fontWeight: FontWeight.w600)),
        ));
        lastBatch = batch;
        lastLabel = null;
      }
      final label = ((r['label'] as String?)?.trim().isNotEmpty ?? false) ? r['label'] as String : 'Other materials';
      if (label != lastLabel) {
        out.add(Padding(
          padding: const EdgeInsets.only(top: 14, bottom: 8),
          child: Text(label.toUpperCase(),
              style: GoogleFonts.outfit(
                  color: AppTheme.gold, fontSize: 11, fontWeight: FontWeight.w600, letterSpacing: 1.4)),
        ));
        lastLabel = label;
      }
      out.add(_item(r));
    }
    return out;
  }

  Widget _item(Map<String, dynamic> r) {
    final kind = (r['kind'] ?? 'other') as String;
    final busy = _busyId == r['id'];
    final day = DateFormat('d MMM').format(DateTime.parse(r['created_at'] as String).toLocal());
    final icon = kind == 'notebook'
        ? Icons.code_rounded
        : kind == 'slides'
            ? Icons.description_outlined
            : Icons.folder_outlined;
    final col = kind == 'slides' ? AppTheme.gold : AppTheme.teal;
    return Container(
      margin: const EdgeInsets.only(bottom: 10),
      padding: const EdgeInsets.all(14),
      decoration: BoxDecoration(
        color: AppTheme.surface,
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: AppTheme.border),
      ),
      child: Row(children: [
        Container(
          width: 40,
          height: 40,
          decoration: BoxDecoration(color: col.withOpacity(0.12), borderRadius: BorderRadius.circular(10)),
          child: Icon(icon, color: col, size: 20),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text((r['title'] ?? '') as String,
                style: GoogleFonts.outfit(color: AppTheme.cream, fontSize: 14, fontWeight: FontWeight.w500)),
            const SizedBox(height: 3),
            Text('${_kindLabel[kind] ?? 'File'} · ${_size(r['size_bytes'])} · added $day',
                style: GoogleFonts.outfit(color: AppTheme.fog2, fontSize: 11.5)),
          ]),
        ),
        const SizedBox(width: 8),
        IconButton(
          tooltip: 'Download',
          onPressed: busy ? null : () => _download(r),
          icon: busy
              ? const SizedBox(
                  width: 18, height: 18, child: CircularProgressIndicator(strokeWidth: 2, color: AppTheme.gold))
              : const Icon(Icons.download_rounded, color: AppTheme.gold),
        ),
      ]),
    );
  }

  Widget _empty(String text) => Container(
        margin: const EdgeInsets.only(top: 8),
        padding: const EdgeInsets.all(18),
        decoration: BoxDecoration(
          color: AppTheme.surface,
          borderRadius: BorderRadius.circular(14),
          border: Border.all(color: AppTheme.border),
        ),
        child: Text(text, style: GoogleFonts.outfit(color: AppTheme.fog, fontSize: 13, height: 1.5)),
      );
}
