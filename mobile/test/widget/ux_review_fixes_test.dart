import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:control_gastos_app/core/theme/app_semantic_colors.dart';
import 'package:control_gastos_app/core/utils/formatters.dart';
import 'package:control_gastos_app/core/utils/whats_new.dart';
import 'package:control_gastos_app/data/repositories/expense_repository.dart';
import 'package:control_gastos_app/data/repositories/recurring_repository.dart';
import 'package:control_gastos_app/features/categories/screens/categories_screen.dart';
import 'package:control_gastos_app/features/dashboard/widgets/balance_card.dart';
import 'package:control_gastos_app/features/dashboard/widgets/pending_recurring_card.dart';
import 'package:control_gastos_app/features/dashboard/widgets/projection_banner.dart';
import 'package:control_gastos_app/features/expenses/providers/expense_provider.dart';
import 'package:control_gastos_app/features/expenses/screens/expense_form_screen.dart';
import 'package:control_gastos_app/features/recurring/providers/recurring_provider.dart';
import 'package:control_gastos_app/features/recurring/screens/recurring_list_screen.dart';

// Correcciones de las revisiones de UX del 2026-12-06 (Lucas, números del inicio y Sofía).

Widget _wrap(Widget child) => ProviderScope(
      child: MaterialApp(
        theme: ThemeData(extensions: const [AppSemanticColors.light]),
        home: Scaffold(body: child),
      ),
    );

class _LimitRepository extends ExpenseRepository {
  @override
  Future<List<dynamic>> getCategories() async => <dynamic>[
        <String, dynamic>{
          'id': 1,
          'name': 'Alimentación',
          'type': 'EXPENSE',
          'parent': null,
          'is_system': true,
          'color': '#28a745',
          'icon': 'bi-basket',
        },
        <String, dynamic>{
          'id': 2,
          'name': 'Café / Restó',
          'type': 'EXPENSE',
          'parent': 1,
          'is_system': false,
          'color': '#fd7e14',
          'icon': 'bi-cup-hot',
          'monthly_alert_threshold': '60000.00',
          'current_month_spent': '48000.00',
          'is_over_alert_threshold': false,
        },
        <String, dynamic>{
          'id': 3,
          'name': 'Supermercado',
          'type': 'EXPENSE',
          'parent': 1,
          'is_system': false,
          'color': '#28a745',
          'icon': 'bi-basket',
          'monthly_alert_threshold': '250000.00',
          'current_month_spent': '60500.00',
          'is_over_alert_threshold': false,
        },
      ];
}

class _RecurringRepository extends RecurringRepository {
  final paid = <(int, double?)>[];

  @override
  Future<List<dynamic>> getRecurring() async => <dynamic>[
        <String, dynamic>{
          'id': 7,
          'name': 'Luz',
          'is_active': true,
          'status': 'pending',
          'due_day': 20,
          'display_amount': '47800.00',
          'last_expense_amount': '47800.00',
          'category_color': '#ffc107',
        },
      ];

  @override
  Future<Map<String, dynamic>> markPaid(int id, {double? amount}) async {
    paid.add((id, amount));
    return {};
  }
}

void main() {
  setUp(() => SharedPreferences.setMockInitialValues({}));

  group('Montos y fechas como en la web', () {
    test('el signo negativo va antes del símbolo', () {
      expect(formatArs(-1225550), '-\$ 1.225.550');
      expect(formatMoney(-20, 'USD'), '-US\$ 20');
      expect(formatArs(1500), '\$ 1.500');
    });

    test('las fechas de la API se muestran dd/MM/aaaa', () {
      expect(formatApiDate('2026-12-06'), '06/12/2026');
      expect(formatApiDate(''), '');
    });
  });

  group('Balance que descuenta lo ahorrado', () {
    testWidgets('aclara cuánto descontó', (tester) async {
      await tester.pumpWidget(_wrap(const BalanceCard(
        totalIncome: '500000.00',
        totalExpenses: '30000.00',
        balance: '330000.00',
        savingsDeposits: '140000.00',
      )));
      expect(
        find.text('Ya descuenta \$ 140.000 que guardaste en tus metas este mes.'),
        findsOneWidget,
      );
    });

    testWidgets('sin depósitos no muestra la aclaración', (tester) async {
      await tester.pumpWidget(_wrap(const BalanceCard(
        totalIncome: '500000.00',
        totalExpenses: '30000.00',
        balance: '470000.00',
        savingsDeposits: '0',
      )));
      expect(find.textContaining('Ya descuenta'), findsNothing);
    });
  });

  group('Proyección', () {
    testWidgets('dice qué es el monto de la derecha', (tester) async {
      await tester.pumpWidget(_wrap(const ProjectionBanner(
        projectedExpense: '100000',
        projectedBalance: '-25000',
      )));
      expect(find.text('Te faltaría'), findsOneWidget);
      expect(find.text('-\$ 25.000'), findsOneWidget);
    });
  });

  group('Gastos fijos del inicio', () {
    testWidgets('en singular cuando es uno', (tester) async {
      await tester.pumpWidget(_wrap(const PendingRecurringCard(
        pending: [
          {'id': 1, 'name': 'Luz', 'status': 'pending', 'due_day': 20, 'display_amount': '47800.00'},
        ],
        totalRecurring: 2,
      )));
      expect(find.text('1 pagado'), findsOneWidget);
      expect(find.text('1 pendiente'), findsOneWidget);
    });
  });

  group('Límites de categoría', () {
    testWidgets('se ve lo gastado contra el límite antes de superarlo', (tester) async {
      tester.view.physicalSize = const Size(1080, 2400);
      tester.view.devicePixelRatio = 2.5;
      addTearDown(tester.view.reset);
      await tester.pumpWidget(ProviderScope(
        overrides: [expenseRepositoryProvider.overrideWithValue(_LimitRepository())],
        child: MaterialApp(
          theme: ThemeData(extensions: const [AppSemanticColors.light]),
          home: const CategoriesScreen(),
        ),
      ));
      await tester.pumpAndSettle();
      await tester.tap(find.text('Alimentación'));
      await tester.pumpAndSettle();

      expect(find.text('\$ 48.000 de \$ 60.000 este mes'), findsOneWidget);
      expect(find.text('\$ 60.500 de \$ 250.000 este mes'), findsOneWidget);
      // Café / Restó pasó el 80 %: lleva el ícono de aviso; Supermercado no.
      expect(find.byIcon(Icons.warning_amber_rounded), findsOneWidget);
    });
  });

  group('Formulario de gasto en una cuenta nueva', () {
    Future<void> pumpForm(WidgetTester tester, List<dynamic> categories) async {
      tester.view.physicalSize = const Size(1440, 2400);
      tester.view.devicePixelRatio = 3;
      addTearDown(tester.view.reset);
      final router = GoRouter(
        initialLocation: '/form',
        routes: [
          GoRoute(
            path: '/',
            builder: (_, _) => const Scaffold(body: Text('lista')),
            routes: [GoRoute(path: 'form', builder: (_, _) => const ExpenseFormScreen())],
          ),
        ],
      );
      await tester.pumpWidget(ProviderScope(
        overrides: [categoriesProvider.overrideWith((ref) async => categories)],
        child: MaterialApp.router(
          theme: ThemeData(extensions: const [AppSemanticColors.light]),
          routerConfig: router,
        ),
      ));
      await tester.pumpAndSettle();
    }

    Future<void> chooseGroup(WidgetTester tester, String name) async {
      await tester.tap(find.text('Seleccioná un grupo'));
      await tester.pumpAndSettle();
      await tester.tap(find.text(name).last);
      await tester.pumpAndSettle();
    }

    testWidgets('un grupo vacío ofrece crear la categoría ahí mismo', (tester) async {
      await pumpForm(tester, <dynamic>[
        <String, dynamic>{'id': 1, 'name': 'Alimentación', 'type': 'EXPENSE', 'parent': null},
      ]);
      await chooseGroup(tester, 'Alimentación');

      expect(find.text('Crear una categoría acá'), findsOneWidget);
      await tester.tap(find.text('Crear una categoría acá'));
      await tester.pumpAndSettle();
      expect(find.text('Nueva subcategoría en "Alimentación"'), findsOneWidget);
    });

    testWidgets('con una sola categoría en el grupo queda elegida', (tester) async {
      await pumpForm(tester, <dynamic>[
        <String, dynamic>{'id': 1, 'name': 'Sin clasificar', 'type': 'EXPENSE', 'parent': null},
        <String, dynamic>{'id': 2, 'name': 'Varios', 'type': 'EXPENSE', 'parent': 1},
      ]);
      await chooseGroup(tester, 'Sin clasificar');

      expect(find.text('Varios'), findsOneWidget);
      expect(find.text('Seleccioná una categoría'), findsNothing);
    });

    testWidgets('elegir el grupo después del monto no reabre el teclado', (tester) async {
      await pumpForm(tester, <dynamic>[
        <String, dynamic>{'id': 1, 'name': 'Alimentación', 'type': 'EXPENSE', 'parent': null},
        <String, dynamic>{'id': 2, 'name': 'Supermercado', 'type': 'EXPENSE', 'parent': 1},
      ]);
      await tester.enterText(find.byType(TextFormField).first, '8000');
      await tester.pumpAndSettle();
      expect(tester.testTextInput.isVisible, isTrue);

      await chooseGroup(tester, 'Alimentación');

      expect(tester.testTextInput.isVisible, isFalse);
    });
  });

  group('Novedades', () {
    Future<void> openHome(WidgetTester tester) async {
      PackageInfo.setMockInitialValues(
        appName: 'Control de Gastos',
        packageName: 'app.controlgastos',
        version: '1.37.2',
        buildNumber: '51',
        buildSignature: '',
      );
      await tester.pumpWidget(MaterialApp(
        home: Builder(
          builder: (context) => TextButton(
            onPressed: () => maybeShowWhatsNewDialog(context),
            child: const Text('abrir'),
          ),
        ),
      ));
      await tester.tap(find.text('abrir'));
      await tester.pumpAndSettle();
    }

    testWidgets('una instalación nueva no las muestra pero las marca vistas', (tester) async {
      await openHome(tester);
      expect(find.textContaining('Novedades'), findsNothing);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getString('whats_new_seen_version'), '1.37.2');
    });

    testWidgets('quien actualiza desde otra versión las ve', (tester) async {
      SharedPreferences.setMockInitialValues({'whats_new_seen_version': '1.37.1'});
      await openHome(tester);
      expect(find.text('Novedades v1.37.2'), findsOneWidget);
    });
  });

  group('Pagar un gasto fijo', () {
    testWidgets('tocar la fila abre el pago con el monto editable', (tester) async {
      final repo = _RecurringRepository();
      await tester.pumpWidget(ProviderScope(
        overrides: [recurringRepositoryProvider.overrideWithValue(repo)],
        child: MaterialApp(
          theme: ThemeData(extensions: const [AppSemanticColors.light]),
          home: const RecurringListScreen(),
        ),
      ));
      await tester.pumpAndSettle();

      expect(find.byTooltip('Marcar pagado'), findsOneWidget);
      await tester.tap(find.text('Luz'));
      await tester.pumpAndSettle();

      expect(find.text('Registrar pago de "Luz"'), findsOneWidget);
      await tester.enterText(find.byType(TextField), '52300');
      await tester.tap(find.text('Registrar'));
      await tester.pumpAndSettle();

      expect(repo.paid.single, (7, 52300.0));
    });
  });
}
