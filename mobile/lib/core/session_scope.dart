import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

// Cada sesión tiene su propio ProviderScope: al cerrar sesión se descarta entero, así
// ningún provider (tampoco los que se agreguen después) le muestra a la cuenta siguiente
// los datos de la anterior.
final sessionGeneration = ValueNotifier<int>(0);

void resetSession() => sessionGeneration.value++;

class SessionScope extends StatelessWidget {
  const SessionScope({super.key, required this.child});

  final Widget child;

  @override
  Widget build(BuildContext context) {
    return ValueListenableBuilder<int>(
      valueListenable: sessionGeneration,
      builder: (_, generation, child) => ProviderScope(key: ValueKey(generation), child: child!),
      child: child,
    );
  }
}
