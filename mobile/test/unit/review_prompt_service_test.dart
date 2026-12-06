import 'package:flutter_test/flutter_test.dart';
import 'package:in_app_review/in_app_review.dart';
import 'package:mockito/annotations.dart';
import 'package:mockito/mockito.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:control_gastos_app/data/services/review_prompt_service.dart';

import 'review_prompt_service_test.mocks.dart';

@GenerateMocks([InAppReview])
void main() {
  late MockInAppReview review;
  late DateTime now;
  late ReviewPromptService service;

  final start = DateTime(2026, 12, 1, 10);

  Future<void> saveExpenses(int count) async {
    for (var i = 0; i < count; i++) {
      await service.onExpenseSaved();
    }
  }

  setUp(() {
    SharedPreferences.setMockInitialValues({});
    review = MockInAppReview();
    when(review.isAvailable()).thenAnswer((_) async => true);
    when(review.requestReview()).thenAnswer((_) async {});
    now = start;
    service = ReviewPromptService(review, now: () => now);
  });

  test('con menos de 10 gastos no pide', () async {
    await saveExpenses(1);
    now = start.add(const Duration(days: 30));
    await saveExpenses(8);

    verifyNever(review.requestReview());
  });

  test('con 10 gastos pero antes de los 7 días no pide', () async {
    await saveExpenses(1);
    now = start.add(const Duration(days: 6));
    await saveExpenses(9);

    verifyNever(review.requestReview());
  });

  test('al cumplir 10 gastos y 7 días pide una vez', () async {
    await saveExpenses(1);
    now = start.add(const Duration(days: 7));
    await saveExpenses(9);

    verify(review.requestReview()).called(1);
  });

  test('no vuelve a pedir antes de 90 días', () async {
    await saveExpenses(1);
    now = start.add(const Duration(days: 7));
    await saveExpenses(9);
    now = now.add(const Duration(days: 89));
    await saveExpenses(5);

    verify(review.requestReview()).called(1);
  });

  test('vuelve a pedir a los 90 días y nunca más de 3 veces', () async {
    await saveExpenses(1);
    now = start.add(const Duration(days: 7));
    await saveExpenses(9);
    for (var i = 0; i < 4; i++) {
      now = now.add(const Duration(days: 90));
      await saveExpenses(1);
    }

    verify(review.requestReview()).called(3);
  });

  test('si Play no lo tiene disponible no pide ni cuenta el intento', () async {
    when(review.isAvailable()).thenAnswer((_) async => false);
    await saveExpenses(1);
    now = start.add(const Duration(days: 7));
    await saveExpenses(9);
    verifyNever(review.requestReview());

    when(review.isAvailable()).thenAnswer((_) async => true);
    await saveExpenses(1);

    verify(review.requestReview()).called(1);
  });

  test('un error de Play no se propaga', () async {
    when(review.requestReview()).thenThrow(Exception('sin Play Services'));
    await saveExpenses(1);
    now = start.add(const Duration(days: 7));

    await expectLater(saveExpenses(9), completes);
  });
}
