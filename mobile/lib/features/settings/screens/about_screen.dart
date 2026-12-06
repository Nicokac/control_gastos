import 'package:flutter/material.dart';
import 'package:package_info_plus/package_info_plus.dart';
import 'package:share_plus/share_plus.dart';
import 'package:url_launcher/url_launcher.dart';
import '../../../core/constants/api_constants.dart';

class AboutScreen extends StatelessWidget {
  const AboutScreen({super.key});

  Future<void> _openUrl(BuildContext context, Uri uri) async {
    try {
      final launched = await launchUrl(uri, mode: LaunchMode.externalApplication);
      if (!launched && context.mounted) {
        _showOpenError(context);
      }
    } catch (_) {
      if (context.mounted) _showOpenError(context);
    }
  }

  void _showOpenError(BuildContext context) {
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('No se pudo abrir el enlace.')),
    );
  }

  Future<void> _openWebsite(BuildContext context) =>
      _openUrl(context, Uri.parse(ApiConstants.websiteUrl));

  Future<void> _sendEmail(BuildContext context) =>
      _openUrl(context, Uri(scheme: 'mailto', path: ApiConstants.developerEmail));

  Future<void> _openCafecito(BuildContext context) =>
      _openUrl(context, Uri.parse(ApiConstants.cafesitoUrl));

  Future<void> _openPlayStore(BuildContext context) =>
      _openUrl(context, Uri.parse(ApiConstants.playStoreUrl));

  Future<void> _recommend() => SharePlus.instance.share(
        ShareParams(
          text: 'Uso Control de Gastos para ordenar mis finanzas y está buenísima. '
              'Bajala gratis: ${ApiConstants.recommendUrl}',
          subject: 'Control de Gastos',
        ),
      );

  Future<void> _openTerms(BuildContext context) =>
      _openUrl(context, Uri.parse(ApiConstants.termsUrl));

  Future<void> _openPrivacy(BuildContext context) =>
      _openUrl(context, Uri.parse(ApiConstants.privacyUrl));

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Acerca de')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Center(
            child: Column(
              children: [
                Container(
                  width: 72,
                  height: 72,
                  decoration: BoxDecoration(
                    color: Theme.of(
                      context,
                    ).colorScheme.primary.withValues(alpha: 0.1),
                    shape: BoxShape.circle,
                  ),
                  child: Icon(
                    Icons.account_balance_wallet_outlined,
                    size: 36,
                    color: Theme.of(context).colorScheme.primary,
                  ),
                ),
                const SizedBox(height: 12),
                Text(
                  'Control de Gastos',
                  style: Theme.of(
                    context,
                  ).textTheme.titleLarge?.copyWith(fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 4),
                FutureBuilder<PackageInfo>(
                  future: PackageInfo.fromPlatform(),
                  builder: (context, snapshot) {
                    final version = snapshot.data?.version;
                    return Text(
                      version == null ? 'Versión…' : 'Versión $version',
                      style: TextStyle(color: Colors.grey[600]),
                    );
                  },
                ),
              ],
            ),
          ),
          const SizedBox(height: 24),
          Card(
            child: Column(
              children: [
                ListTile(
                  leading: const Icon(Icons.public_outlined),
                  title: const Text('Sitio web'),
                  subtitle: const Text(ApiConstants.websiteUrl),
                  onTap: () => _openWebsite(context),
                ),
                const Divider(height: 1),
                ListTile(
                  leading: const Icon(Icons.person_outline),
                  title: const Text('Desarrollador'),
                  subtitle: const Text(ApiConstants.developerName),
                ),
                const Divider(height: 1),
                ListTile(
                  leading: const Icon(Icons.email_outlined),
                  title: const Text('Contacto'),
                  subtitle: const Text(ApiConstants.developerEmail),
                  onTap: () => _sendEmail(context),
                ),
                const Divider(height: 1),
                ListTile(
                  leading: const Icon(Icons.share_outlined),
                  title: const Text('Recomendar la app'),
                  subtitle: const Text('Compartí el link de descarga con quien quieras'),
                  onTap: _recommend,
                ),
                const Divider(height: 1),
                ListTile(
                  leading: const Icon(Icons.star_outline),
                  title: const Text('Calificar la app'),
                  subtitle: const Text('Tu opinión en Google Play nos ayuda a llegar a más personas'),
                  onTap: () => _openPlayStore(context),
                ),
                const Divider(height: 1),
                ListTile(
                  leading: const Icon(Icons.description_outlined),
                  title: const Text('Términos y condiciones'),
                  onTap: () => _openTerms(context),
                ),
                const Divider(height: 1),
                ListTile(
                  leading: const Icon(Icons.privacy_tip_outlined),
                  title: const Text('Política de privacidad'),
                  onTap: () => _openPrivacy(context),
                ),
              ],
            ),
          ),
          const SizedBox(height: 16),
          FilledButton.icon(
            onPressed: () => _openCafecito(context),
            icon: const Icon(Icons.coffee_outlined, color: Colors.white),
            label: const Text(
              'Invitame un Cafecito',
              style: TextStyle(color: Colors.white),
            ),
            style: FilledButton.styleFrom(
              backgroundColor: const Color(0xFF7C64BF),
              minimumSize: const Size(double.infinity, 48),
            ),
          ),
        ],
      ),
    );
  }
}
