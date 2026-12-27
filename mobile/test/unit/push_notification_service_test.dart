import 'dart:async';

import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:mockito/annotations.dart';
import 'package:mockito/mockito.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:control_gastos_app/data/repositories/notification_repository.dart';
import 'package:control_gastos_app/data/services/push_notification_service.dart';

import 'push_notification_service_test.mocks.dart';

@GenerateMocks([FirebaseMessaging, NotificationRepository, NotificationSettings])
void main() {
  late MockFirebaseMessaging messaging;
  late MockNotificationRepository repository;
  late StreamController<String> registered;
  late PushNotificationService service;

  void givenPermission(AuthorizationStatus status) {
    final settings = MockNotificationSettings();
    when(settings.authorizationStatus).thenReturn(status);
    when(messaging.requestPermission()).thenAnswer((_) async => settings);
  }

  setUp(() {
    SharedPreferences.setMockInitialValues({});
    messaging = MockFirebaseMessaging();
    repository = MockNotificationRepository();
    registered = StreamController<String>.broadcast();
    when(messaging.onRegistered).thenAnswer((_) => registered.stream);
    when(messaging.register()).thenAnswer((_) async {});
    when(messaging.unregister()).thenAnswer((_) async {});
    when(repository.registerToken(any)).thenAnswer((_) async {});
    when(repository.unregisterToken(any)).thenAnswer((_) async {});
    service = PushNotificationService(messaging, repository);
  });

  tearDown(() => registered.close());

  group('PushNotificationService — registerDevice', () {
    test('sin permiso no registra en Firebase ni en el backend', () async {
      givenPermission(AuthorizationStatus.denied);

      await service.registerDevice();

      verifyNever(messaging.register());
      verifyNever(repository.registerToken(any));
    });

    test('con permiso registra en Firebase', () async {
      givenPermission(AuthorizationStatus.authorized);

      await service.registerDevice();

      verify(messaging.register()).called(1);
    });

    test('al recibir el FID lo envía al backend y lo guarda', () async {
      givenPermission(AuthorizationStatus.authorized);

      await service.registerDevice();
      registered.add('fid-nuevo');
      await pumpEventQueue();

      verify(repository.registerToken('fid-nuevo')).called(1);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getString('push_registered_fid'), 'fid-nuevo');
    });

    test('reenvía el FID guardado aunque Firebase no lo vuelva a emitir', () async {
      SharedPreferences.setMockInitialValues({'push_registered_fid': 'fid-guardado'});
      givenPermission(AuthorizationStatus.authorized);

      await service.registerDevice();

      verify(repository.registerToken('fid-guardado')).called(1);
    });

    test('sin red guarda el FID igual para reenviarlo después', () async {
      givenPermission(AuthorizationStatus.authorized);
      when(repository.registerToken(any)).thenThrow(Exception('sin red'));

      await service.registerDevice();
      registered.add('fid-sin-red');
      await pumpEventQueue();

      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getString('push_registered_fid'), 'fid-sin-red');
    });
  });

  group('routeForPushData', () {
    test('el recordatorio de gastos fijos abre Gastos fijos', () {
      expect(routeForPushData({'type': 'recurring_reminder'}), '/recurring');
    });

    test('el gasto fijo vencido abre Gastos fijos', () {
      expect(routeForPushData({'type': 'recurring_overdue'}), '/recurring');
    });

    test('la alerta de umbral del período abre Gastos', () {
      expect(routeForPushData({'type': 'spending_threshold'}), '/expenses');
    });

    test('el resumen semanal abre Gastos', () {
      expect(routeForPushData({'type': 'weekly_summary'}), '/expenses');
    });

    test('el recordatorio diario abre Gastos', () {
      expect(routeForPushData({'type': 'daily_reminder'}), '/expenses');
    });

    test('la alerta de límite de subcategoría abre Categorías', () {
      expect(routeForPushData({'type': 'category_threshold'}), '/categories');
    });

    test('un tipo desconocido no navega', () {
      expect(routeForPushData({'type': 'otro'}), isNull);
    });

    test('ingreso fijo sin registrar abre Ingresos', () {
      expect(routeForPushData({'type': 'income_expected'}), '/income');
    });

    test('inicio del período abre el dashboard, donde está el sobrante', () {
      expect(routeForPushData({'type': 'period_start'}), '/dashboard');
    });

    test('sin tipo no navega', () {
      expect(routeForPushData({}), isNull);
    });

    test('Tu año no tiene pantalla en la app', () {
      expect(routeForPushData({'type': 'annual_summary'}), isNull);
    });
  });

  group('webUrlForPushData', () {
    test('Tu año abre el resumen del año que manda el push', () {
      expect(
        webUrlForPushData({'type': 'annual_summary', 'year': '2026'}).toString(),
        'https://controldegastos.ar/dashboard/tu-ano/2026/',
      );
    });

    test('Tu año sin año abre el último resumen', () {
      expect(
        webUrlForPushData({'type': 'annual_summary'}).toString(),
        'https://controldegastos.ar/dashboard/tu-ano/',
      );
    });

    test('un año que no es número no se pone en el link', () {
      expect(
        webUrlForPushData({'type': 'annual_summary', 'year': '../x'}).toString(),
        'https://controldegastos.ar/dashboard/tu-ano/',
      );
    });

    test('los avisos con pantalla en la app no abren la web', () {
      expect(webUrlForPushData({'type': 'weekly_summary'}), isNull);
      expect(webUrlForPushData({}), isNull);
    });
  });

  group('PushNotificationService — unregisterDevice', () {
    test('desactiva el FID guardado en el backend y lo borra', () async {
      SharedPreferences.setMockInitialValues({'push_registered_fid': 'fid-guardado'});

      await service.unregisterDevice();

      verify(repository.unregisterToken('fid-guardado')).called(1);
      verify(messaging.unregister()).called(1);
      final prefs = await SharedPreferences.getInstance();
      expect(prefs.getString('push_registered_fid'), isNull);
    });

    test('sin FID guardado solo se desregistra de Firebase', () async {
      await service.unregisterDevice();

      verifyNever(repository.unregisterToken(any));
      verify(messaging.unregister()).called(1);
    });

    test('después del logout deja de escuchar nuevos FID', () async {
      givenPermission(AuthorizationStatus.authorized);
      await service.registerDevice();

      await service.unregisterDevice();
      registered.add('fid-tardio');
      await pumpEventQueue();

      verifyNever(repository.registerToken('fid-tardio'));
    });
  });
}
