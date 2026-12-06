import 'package:intl/intl.dart';

// El signo va antes del símbolo ("-\$ 1.500"), como en la web.
String formatArs(double value) => formatMoney(value, 'ARS');

String formatArsString(String raw) {
  return formatArs(double.tryParse(raw) ?? 0);
}

String currencySymbol(String? currency) => currency == 'USD' ? 'US\$' : '\$';

// Para montos en la moneda propia de un registro (por ejemplo, una meta en dólares).
String formatMoney(double value, String? currency) {
  final formatted = NumberFormat('#,##0.##', 'es_AR').format(value.abs());
  final sign = value < 0 ? '-' : '';
  return '$sign${currencySymbol(currency)} $formatted';
}

// Fecha de la API ("2026-12-06") como se muestra en el resto de la app ("06/12/2026").
String formatApiDate(String raw) {
  final date = DateTime.tryParse(raw);
  return date == null ? raw : DateFormat('dd/MM/yyyy').format(date);
}

// Convierte input del usuario en formato argentino (1.234,56) a double.
// Elimina puntos de miles y reemplaza coma decimal por punto.
double? parseArgentineAmount(String input) {
  final normalized = input.replaceAll('.', '').replaceAll(',', '.');
  return double.tryParse(normalized);
}

// Monto que devuelve la API ("8500.00") al formato que lee parseArgentineAmount
// ("8500" o "1500,50"): pasado tal cual, el punto decimal se tomaría como de miles.
String apiAmountToInput(String apiAmount) {
  final value = double.tryParse(apiAmount);
  if (value == null) return apiAmount;
  if (value == value.truncateToDouble()) return value.toStringAsFixed(0);
  return value.toStringAsFixed(2).replaceAll('.', ',');
}
