import 'package:flutter/foundation.dart';
import 'package:in_app_review/in_app_review.dart';
import 'package:shared_preferences/shared_preferences.dart';

const _kExpenseCountKey = 'review_expense_count';
const _kFirstUseKey = 'review_first_use';
const _kLastAskedKey = 'review_last_asked';
const _kTimesAskedKey = 'review_times_asked';

/// Pide la calificación en Play después de un gasto guardado, cuando la app ya se usa de verdad.
///
/// Play aplica además su propia cuota y puede no mostrar el cuadro; la API no
/// informa si la persona calificó, por eso los límites propios son conservadores.
class ReviewPromptService {
  static const minExpenses = 10;
  static const minDaysSinceFirstUse = 7;
  static const daysBetweenAsks = 90;
  static const maxAsks = 3;

  final InAppReview _review;
  final DateTime Function() _now;

  ReviewPromptService(this._review, {DateTime Function()? now}) : _now = now ?? DateTime.now;

  Future<void> onExpenseSaved() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final now = _now();
      final firstUse = DateTime.tryParse(prefs.getString(_kFirstUseKey) ?? '');
      if (firstUse == null) {
        await prefs.setString(_kFirstUseKey, now.toIso8601String());
      }
      final count = (prefs.getInt(_kExpenseCountKey) ?? 0) + 1;
      await prefs.setInt(_kExpenseCountKey, count);

      if (!_shouldAsk(prefs, now, firstUse ?? now, count)) return;
      if (!await _review.isAvailable()) return;

      await prefs.setString(_kLastAskedKey, now.toIso8601String());
      await prefs.setInt(_kTimesAskedKey, (prefs.getInt(_kTimesAskedKey) ?? 0) + 1);
      await _review.requestReview();
    } catch (e) {
      debugPrint('Calificación: no se pudo pedir: $e');
    }
  }

  bool _shouldAsk(SharedPreferences prefs, DateTime now, DateTime firstUse, int count) {
    if (count < minExpenses) return false;
    if (now.difference(firstUse).inDays < minDaysSinceFirstUse) return false;
    if ((prefs.getInt(_kTimesAskedKey) ?? 0) >= maxAsks) return false;
    final lastAsked = DateTime.tryParse(prefs.getString(_kLastAskedKey) ?? '');
    return lastAsked == null || now.difference(lastAsked).inDays >= daysBetweenAsks;
  }
}
