class ApiConstants {
  static const String baseUrl = String.fromEnvironment(
    'API_BASE_URL',
    defaultValue: 'https://control-gastos-fr8z.onrender.com/api/v1',
  );

  // Resumen de novedades de la versión actual (DT-068) — actualizar junto con el bump de pubspec.yaml.
  static const String latestReleaseSummary =
      'Tu año: del 1 al 7 de enero te llega una notificación con el resumen de tu año. Al tocarla se abre en el navegador. '
      'Nuevo recordatorio diario: si lo activás en Notificaciones, a las 22 te avisamos cuando ese día no cargaste ningún gasto. '
      'Y en Acerca de ahora podés recomendar la app a quien quieras o calificarla en Google Play. '
      'Además, en Categorías ves cuánto llevás gastado de cada límite, y al pagar un gasto fijo podés corregir el monto.';
  static const String websiteUrl = 'https://controldegastos.ar';
  static const String termsUrl =
      'https://controldegastos.ar/terms/';
  static const String privacyUrl =
      'https://controldegastos.ar/privacy/';
  static const String developerName = 'Nicolás Kachuk';
  static const String developerEmail = 'contacto@controldegastos.ar';
  static const String cafesitoUrl = 'https://cafecito.app/niicok';
  static const String playStoreUrl =
      'https://play.google.com/store/apps/details?id=app.controlgastos';
  static const String recommendUrl =
      '$playStoreUrl&utm_source=app&utm_campaign=recomendar';

  static const String tokenObtain = '/auth/token/';
  static const String tokenRefresh = '/auth/token/refresh/';
  static const String register = '/auth/register/';
  static const String me = '/auth/me/';
  static const String passwordResetRequest = '/auth/password/reset/';
  static const String passwordResetConfirm = '/auth/password/reset/confirm/';

  static const String categories = '/categories/';
  static const String categoryRules = '/category-rules/';
  static const String expenses = '/expenses/';
  static const String expenseQuickParse = '/expenses/quick-parse/';
  static const String expenseQuickCreate = '/expenses/quick-create/';
  static const String income = '/income/';
  static const String savings = '/savings/';
  static const String rolloverSuggestions = '/rollover-suggestions/';
  static const String recurring = '/recurring/';
  static const String recurringSuggestions = '/recurring/suggestions/';
  static const String recurringDismissSuggestion = '/recurring/dismiss-suggestion/';
  static const String recurringIncome = '/recurring-income/';
  static const String sharedExpenses = '/shared-expenses/';
  static const String householdMembers = '/household-members/';
  static const String dashboard = '/dashboard/';
  static const String feedback = '/feedback/';
  static const String notifications = '/notifications/';
  static const String notificationsUnreadCount = '/notifications/unread-count/';
  static const String notificationsMarkRead = '/notifications/mark-read/';
  static const String deviceToken = '/notifications/device-token/';
}
