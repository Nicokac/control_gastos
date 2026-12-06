import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:share_plus_platform_interface/share_plus_platform_interface.dart';
import 'package:url_launcher_platform_interface/link.dart';
import 'package:url_launcher_platform_interface/url_launcher_platform_interface.dart';
import 'package:control_gastos_app/features/settings/screens/about_screen.dart';

class _FakeLauncher extends UrlLauncherPlatform {
  final launched = <String>[];

  @override
  LinkDelegate? get linkDelegate => null;

  @override
  Future<bool> canLaunch(String url) async => true;

  @override
  Future<bool> launchUrl(String url, LaunchOptions options) async {
    launched.add(url);
    return true;
  }
}

class _FakeShare extends SharePlatform {
  final shared = <ShareParams>[];

  @override
  Future<ShareResult> share(ShareParams params) async {
    shared.add(params);
    return const ShareResult('', ShareResultStatus.success);
  }
}

void main() {
  late _FakeLauncher launcher;
  // SharePlus.instance captura la plataforma en su primer uso: un solo fake para todo el archivo.
  final share = _FakeShare();

  setUpAll(() => SharePlatform.instance = share);

  setUp(() {
    PackageInfo.setMockInitialValues(
      appName: 'Control de Gastos',
      packageName: 'app.controlgastos',
      version: '1.36.1',
      buildNumber: '48',
      buildSignature: '',
    );
    launcher = _FakeLauncher();
    UrlLauncherPlatform.instance = launcher;
    share.shared.clear();
  });

  testWidgets('"Calificar la app" abre la ficha de Google Play', (tester) async {
    await tester.pumpWidget(const MaterialApp(home: AboutScreen()));
    await tester.pumpAndSettle();

    final tile = find.text('Calificar la app');
    await tester.ensureVisible(tile);
    await tester.tap(tile);
    await tester.pumpAndSettle();

    expect(launcher.launched, ['https://play.google.com/store/apps/details?id=app.controlgastos']);
  });

  testWidgets('"Recomendar la app" comparte el link de Play con seguimiento', (tester) async {
    await tester.pumpWidget(const MaterialApp(home: AboutScreen()));
    await tester.pumpAndSettle();

    final tile = find.text('Recomendar la app');
    await tester.ensureVisible(tile);
    await tester.tap(tile);
    await tester.pumpAndSettle();

    expect(share.shared, hasLength(1));
    expect(
      share.shared.single.text,
      contains(
        'https://play.google.com/store/apps/details?id=app.controlgastos'
        '&utm_source=app&utm_campaign=recomendar',
      ),
    );
    expect(launcher.launched, isEmpty);
  });
}
