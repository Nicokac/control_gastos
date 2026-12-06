import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:control_gastos_app/core/session_scope.dart';

final _counter = StateProvider<int>((ref) => 0);

void main() {
  testWidgets('al reiniciar la sesión no queda ningún dato de la anterior', (tester) async {
    await tester.pumpWidget(SessionScope(
      child: MaterialApp(
        home: Consumer(
          builder: (_, ref, _) => TextButton(
            onPressed: () => ref.read(_counter.notifier).state++,
            child: Text('valor ${ref.watch(_counter)}'),
          ),
        ),
      ),
    ));
    await tester.tap(find.text('valor 0'));
    await tester.pump();
    expect(find.text('valor 1'), findsOneWidget);

    resetSession();
    await tester.pump();

    expect(find.text('valor 0'), findsOneWidget);
  });
}
