import 'package:flutter/material.dart';
import '../../../core/theme/app_semantic_colors.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/widgets/sensitive_text.dart';

class PendingRecurringCard extends StatelessWidget {
  final List<dynamic> pending;
  final int totalRecurring;
  final VoidCallback? onViewAll;

  const PendingRecurringCard({
    super.key,
    required this.pending,
    required this.totalRecurring,
    this.onViewAll,
  });

  @override
  Widget build(BuildContext context) {
    final overdueCount = pending.where((r) => r['status'] == 'overdue').length;
    final pendingCount = pending.where((r) => r['status'] == 'pending').length;
    final paid = totalRecurring - pending.length;
    final allPaid = pending.isEmpty;

    return Card(
      elevation: 2,
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Row(
              children: [
                Icon(
                  allPaid ? Icons.check_circle_outline : Icons.warning_amber_rounded,
                  color: allPaid ? Colors.green[600] : Colors.orange,
                  size: 20,
                ),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    'Gastos fijos',
                    style: Theme.of(context).textTheme.titleMedium,
                  ),
                ),
                if (onViewAll != null)
                  TextButton(
                    onPressed: onViewAll,
                    style: TextButton.styleFrom(
                      padding: EdgeInsets.zero,
                      minimumSize: Size.zero,
                      tapTargetSize: MaterialTapTargetSize.shrinkWrap,
                    ),
                    child: const Text('Ver todos'),
                  ),
              ],
            ),
            const SizedBox(height: 12),
            Row(
              children: [
                _SummaryChip(
                  label: paid == 1 ? '1 pagado' : '$paid pagados',
                  color: context.semanticColors.onTrack,
                  icon: Icons.check_circle_outline,
                ),
                const SizedBox(width: 8),
                if (pendingCount > 0)
                  _SummaryChip(
                    label: pendingCount == 1 ? '1 pendiente' : '$pendingCount pendientes',
                    color: context.semanticColors.dueSoon,
                    icon: Icons.schedule,
                  ),
                if (pendingCount > 0 && overdueCount > 0)
                  const SizedBox(width: 8),
                if (overdueCount > 0)
                  _SummaryChip(
                    label: overdueCount == 1 ? '1 vencido' : '$overdueCount vencidos',
                    color: context.semanticColors.overdue,
                    icon: Icons.error_outline,
                  ),
              ],
            ),
            const SizedBox(height: 8),
            _ProgressBar(paid: paid, total: totalRecurring),
            const SizedBox(height: 4),
            Align(
              alignment: Alignment.centerRight,
              child: Text(
                '$paid de $totalRecurring pagados',
                style: TextStyle(fontSize: 11, color: Colors.grey[500]),
              ),
            ),
            if (pending.isNotEmpty) ...[
              const Divider(height: 20),
              ...pending.take(2).map((r) => _RecurringRow(item: r)),
              if (pending.length > 2)
                Padding(
                  padding: const EdgeInsets.only(top: 4),
                  child: Text(
                    '+ ${pending.length - 2} más',
                    style: TextStyle(fontSize: 12, color: Colors.grey[500]),
                  ),
                ),
            ],
          ],
        ),
      ),
    );
  }
}

class _ProgressBar extends StatelessWidget {
  final int paid;
  final int total;
  const _ProgressBar({required this.paid, required this.total});

  @override
  Widget build(BuildContext context) {
    final progress = total > 0 ? paid / total : 0.0;
    return ClipRRect(
      borderRadius: BorderRadius.circular(4),
      child: LinearProgressIndicator(
        value: progress,
        minHeight: 6,
        backgroundColor: Colors.grey[200],
        valueColor: AlwaysStoppedAnimation<Color>(Colors.green[600]!),
      ),
    );
  }
}

class _SummaryChip extends StatelessWidget {
  final String label;
  final Color color;
  final IconData icon;
  const _SummaryChip(
      {required this.label, required this.color, required this.icon});

  @override
  Widget build(BuildContext context) {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color.withValues(alpha: 0.1),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          Icon(icon, size: 12, color: color),
          const SizedBox(width: 4),
          Text(
            label,
            style: TextStyle(
                fontSize: 11, color: color, fontWeight: FontWeight.w600),
          ),
        ],
      ),
    );
  }
}

class _RecurringRow extends StatelessWidget {
  final Map<String, dynamic> item;
  const _RecurringRow({required this.item});

  Color _rowColor(BuildContext context) {
    final isOverdue = item['status'] == 'overdue';
    final days = item['days_until_due'] as int?;
    if (isOverdue) return context.semanticColors.overdue;
    if (days != null && days <= 3) return context.semanticColors.dueSoon;
    return Colors.grey[600]!;
  }

  String _dueLabel() {
    final isOverdue = item['status'] == 'overdue';
    final days = item['days_until_due'] as int?;
    if (isOverdue) return 'Vencido';
    if (days == null) return 'Pendiente';
    if (days == 0) return 'Hoy';
    if (days == 1) return 'Mañana';
    if (days <= 3) return 'En $days días';
    return 'Día ${item['due_day']}';
  }

  @override
  Widget build(BuildContext context) {
    final color = _rowColor(context);
    final amount = item['last_amount'] != null
        ? double.tryParse(item['last_amount'] as String)
        : null;

    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        children: [
          Icon(Icons.repeat, size: 14, color: color),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              item['name'] as String? ?? '',
              style: const TextStyle(fontSize: 13),
              overflow: TextOverflow.ellipsis,
            ),
          ),
          if (amount != null)
            SensitiveText(
              formatArs(amount),
              style: TextStyle(
                  fontSize: 12, fontWeight: FontWeight.bold, color: color),
            ),
          const SizedBox(width: 6),
          Container(
            padding: const EdgeInsets.symmetric(horizontal: 6, vertical: 2),
            decoration: BoxDecoration(
              color: color.withValues(alpha: 0.1),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Text(
              _dueLabel(),
              style: TextStyle(
                  fontSize: 10, color: color, fontWeight: FontWeight.bold),
            ),
          ),
        ],
      ),
    );
  }
}
