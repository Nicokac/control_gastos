import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:package_info_plus/package_info_plus.dart';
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

void main() {
  late _FakeLauncher launcher;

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
}
