import 'dart:math' as math;

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import 'theme.dart';

/// Screens are designed as one phone-width column.
/// Phones stay in portrait; tablets (shortest side ≥ 600 dp) may rotate, and on a wide screen the
/// app is shown as a centred column no wider than [maxContentWidth].
const double maxContentWidth = 840;

bool? _tabletPolicy;

/// Lock phones to portrait, let tablets rotate. Safe to call often: it only talks to the
/// platform when the answer changes (or when [force] is set, e.g. after a full-screen video).
void applyOrientationPolicy(BuildContext context, {bool force = false}) {
  final tablet = MediaQuery.sizeOf(context).shortestSide >= 600;
  if (!force && _tabletPolicy == tablet) return;
  _tabletPolicy = tablet;
  SystemChrome.setPreferredOrientations(
      tablet ? const <DeviceOrientation>[] : const [DeviceOrientation.portraitUp]);
}

/// MaterialApp builder: centre the app at [maxContentWidth] on wide screens, and tell the
/// screens below the narrower width (so anything sized from MediaQuery lays out correctly).
Widget constrainedAppBuilder(BuildContext context, Widget? child) {
  applyOrientationPolicy(context);
  final mq = MediaQuery.of(context);
  final width = mq.size.width;
  if (width <= maxContentWidth || child == null) return child ?? const SizedBox.shrink();
  final w = math.min(width, maxContentWidth);
  return ColoredBox(
    color: AppTheme.bg,
    child: Center(
      child: SizedBox(
        width: w,
        child: MediaQuery(
          data: mq.copyWith(size: Size(w, mq.size.height)),
          child: child,
        ),
      ),
    ),
  );
}
