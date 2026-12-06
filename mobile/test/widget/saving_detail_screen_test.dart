import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:control_gastos_app/core/theme/app_semantic_colors.dart';
import 'package:control_gastos_app/core/utils/formatters.dart';
import 'package:control_gastos_app/features/savings/providers/savings_provider.dart';
import 'package:control_gastos_app/features/savings/screens/saving_detail_screen.dart';

Map<String, dynamic> _saving(String currency) => {
      'id': 1,
      'name': 'Notebook nueva',
      'currency': currency,
      'current_amount': '650.00',
      'target_amount': '1800.00',
      'progress_percentage': 36.1,
      'color': '#6610f2',
      'icon': 'bi-laptop',
    };

Future<void> _pump(WidgetTester tester, String currency) async {
  await tester.pumpWidget(
    ProviderScope(
      overrides: [
        savingMovementsProvider.overrideWith(
          (ref, id) async => [
            {
              'type': 'DEPOSIT',
              'amount': '650.00',
              'description': '',
              'created_at': '2026-12-01T10:00:00Z',
            },
          ],
        ),
      ],
      child: MaterialApp(
        theme: ThemeData(extensions: const [AppSemanticColors.light]),
        home: SavingDetailScreen(saving: _saving(currency)),
      ),
    ),
  );
  await tester.pumpAndSettle();
}

void main() {
  group('formatMoney', () {
    test('usa US\$ para dólares y \$ para pesos', () {
      expect(formatMoney(1800, 'USD'), 'US\$ 1.800');
      expect(formatMoney(1234.5, 'ARS'), '\$ 1.234,5');
      expect(formatMoney(10, null), '\$ 10');
    });
  });

  testWidgets('una meta en dólares muestra US\$ en el progreso y los movimientos',
      (tester) async {
    await _pump(tester, 'USD');

    expect(find.text('US\$ 650 de US\$ 1.800'), findsOneWidget);
    expect(find.text('+ US\$ 650'), findsOneWidget);
  });

  testWidgets('una meta en pesos sigue mostrando \$', (tester) async {
    await _pump(tester, 'ARS');

    expect(find.text('\$ 650 de \$ 1.800'), findsOneWidget);
    expect(find.text('+ \$ 650'), findsOneWidget);
  });
}
