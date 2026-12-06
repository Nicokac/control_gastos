import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../../../core/constants/category_colors.dart';
import '../../../core/theme/app_semantic_colors.dart';
import '../../../core/utils/category_icons.dart';
import '../../../core/widgets/error_state_view.dart';
import '../../../core/utils/formatters.dart';
import '../../../core/widgets/sensitive_text.dart';
import '../../expenses/providers/expense_provider.dart';
import '../../income/providers/income_provider.dart';

// Provider de categorías con invalidación
final allCategoriesProvider = FutureProvider<List<dynamic>>((ref) async {
  final repo = ref.read(expenseRepositoryProvider);
  final response = await repo.getCategories();
  return response;
});

class CategoriesScreen extends ConsumerWidget {
  const CategoriesScreen({super.key});

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final catsAsync = ref.watch(allCategoriesProvider);

    return Scaffold(
      appBar: AppBar(
        title: const Text('Categorías'),
        actions: [
          IconButton(
            icon: const Icon(Icons.auto_fix_high),
            tooltip: 'Reglas',
            onPressed: () => context.push('/categories/rules'),
          ),
          IconButton(
            icon: const Icon(Icons.add),
            onPressed: () => showCategorySheet(context, ref),
          ),
        ],
      ),
      body: catsAsync.when(
        loading: () => const Center(child: CircularProgressIndicator()),
        error: (e, _) => ErrorStateView(
          error: e,
          onRetry: () => ref.invalidate(allCategoriesProvider),
        ),
        data: (cats) => _CategoriesList(cats: cats, ref: ref),
      ),
    );
  }
}

Future<void> showCategorySheet(
  BuildContext context,
  WidgetRef ref, {
  Map<String, dynamic>? parentGroup,
  String? forceType,
  Map<String, dynamic>? existing,
}) {
  return showModalBottomSheet(
    context: context,
    isScrollControlled: true,
    useSafeArea: true,
    shape: const RoundedRectangleBorder(
      borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
    ),
    builder: (ctx) => _CategoryFormSheet(
      parentGroup: parentGroup,
      forceType: forceType,
      existing: existing,
      onSaved: () {
        ref.invalidate(allCategoriesProvider);
        ref.invalidate(categoriesProvider);
        ref.invalidate(incomeCategoriesProvider);
      },
    ),
  );
}

class _CategoriesList extends StatelessWidget {
  final List<dynamic> cats;
  final WidgetRef ref;

  const _CategoriesList({required this.cats, required this.ref});

  @override
  Widget build(BuildContext context) {
    final expenseGroups =
        cats.where((c) => c['type'] == 'EXPENSE' && c['parent'] == null).toList();
    final incomeGroups =
        cats.where((c) => c['type'] == 'INCOME' && c['parent'] == null).toList();

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        _SectionHeader(
          title: 'Gastos',
          color: context.semanticColors.expense,
          onAdd: () => showCategorySheet(context, ref, forceType: 'EXPENSE'),
        ),
        ...expenseGroups.map((group) => _GroupTile(
              group: group,
              subcats: cats
                  .where((c) => c['parent'] == group['id'])
                  .toList(),
              ref: ref,
              onAdd: () => showCategorySheet(context, ref,
                  parentGroup: group, forceType: 'EXPENSE'),
            )),
        const SizedBox(height: 16),
        _SectionHeader(
          title: 'Ingresos',
          color: context.semanticColors.income,
          onAdd: () => showCategorySheet(context, ref, forceType: 'INCOME'),
        ),
        ...incomeGroups.map((group) => _GroupTile(
              group: group,
              subcats: cats
                  .where((c) => c['parent'] == group['id'])
                  .toList(),
              ref: ref,
              onAdd: () => showCategorySheet(context, ref,
                  parentGroup: group, forceType: 'INCOME'),
            )),
      ],
    );
  }
}

class _SectionHeader extends StatelessWidget {
  final String title;
  final Color color;
  final VoidCallback onAdd;

  const _SectionHeader(
      {required this.title, required this.color, required this.onAdd});

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Row(
        children: [
          Container(
            width: 4,
            height: 18,
            decoration: BoxDecoration(
              color: color,
              borderRadius: BorderRadius.circular(2),
            ),
          ),
          const SizedBox(width: 8),
          Expanded(
            child: Text(
              title,
              style: TextStyle(
                  fontSize: 14,
                  fontWeight: FontWeight.bold,
                  color: color),
            ),
          ),
          TextButton.icon(
            onPressed: onAdd,
            icon: Icon(Icons.add, size: 14, color: color),
            label: Text('Nuevo grupo',
                style: TextStyle(fontSize: 12, color: color)),
            style: TextButton.styleFrom(
              padding: EdgeInsets.zero,
              minimumSize: Size.zero,
              tapTargetSize: MaterialTapTargetSize.shrinkWrap,
            ),
          ),
        ],
      ),
    );
  }
}

class _GroupTile extends StatelessWidget {
  final Map<String, dynamic> group;
  final List<dynamic> subcats;
  final WidgetRef ref;
  final VoidCallback onAdd;

  const _GroupTile({
    required this.group,
    required this.subcats,
    required this.ref,
    required this.onAdd,
  });

  Color get _color {
    final hex = group['color'] as String? ?? '#6c757d';
    return Color(int.parse('FF${hex.replaceFirst('#', '')}', radix: 16));
  }

  Future<void> _toggleHidden(BuildContext context, bool isHidden) async {
    try {
      final repo = ref.read(expenseRepositoryProvider);
      if (isHidden) {
        await repo.unhideCategory(group['id'] as int);
      } else {
        await repo.hideCategory(group['id'] as int);
      }
      ref.invalidate(allCategoriesProvider);
      ref.invalidate(categoriesProvider);
      ref.invalidate(incomeCategoriesProvider);
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: const Text('No se pudo actualizar la categoría'),
            backgroundColor: context.semanticColors.danger,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final isSystem = group['is_system'] as bool? ?? false;
    final isHidden = group['is_hidden'] as bool? ?? false;

    return Card(
      margin: const EdgeInsets.only(bottom: 8),
      child: ExpansionTile(
        leading: CircleAvatar(
          radius: 16,
          backgroundColor: _color.withValues(alpha: isHidden ? 0.07 : 0.15),
          child: Icon(Icons.folder_outlined,
              size: 16, color: isHidden ? Colors.grey[400] : _color),
        ),
        title: Row(
          children: [
            Expanded(
              child: Text(group['name'] as String,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                      color: isHidden ? Colors.grey[400] : null)),
            ),
            const SizedBox(width: 6),
            if (isSystem)
              Container(
                padding:
                    const EdgeInsets.symmetric(horizontal: 6, vertical: 1),
                decoration: BoxDecoration(
                  color: Colors.grey[200],
                  borderRadius: BorderRadius.circular(8),
                ),
                child: Text('sistema',
                    style:
                        TextStyle(fontSize: 10, color: Colors.grey[600])),
              ),
            if (isHidden)
              Padding(
                padding: const EdgeInsets.only(left: 6),
                child: Text('oculta para mí',
                    style: TextStyle(fontSize: 11, color: Colors.grey[500])),
              ),
          ],
        ),
        trailing: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            if (isSystem)
              IconButton(
                icon: Icon(
                    isHidden ? Icons.visibility_outlined : Icons.visibility_off_outlined,
                    size: 18, color: Colors.grey[400]),
                tooltip: isHidden ? 'Mostrar' : 'Ocultar para mí',
                onPressed: () => _toggleHidden(context, isHidden),
                padding: EdgeInsets.zero,
                constraints: const BoxConstraints(),
              )
            else
              IconButton(
                icon: Icon(Icons.edit_outlined, size: 18, color: Colors.grey[600]),
                tooltip: 'Editar grupo',
                onPressed: () => showCategorySheet(context, ref,
                    forceType: group['type'] as String, existing: group),
                padding: EdgeInsets.zero,
                constraints: const BoxConstraints(),
              ),
            IconButton(
              icon: const Icon(Icons.add, size: 18),
              onPressed: onAdd,
              tooltip: 'Agregar subcategoría',
              padding: EdgeInsets.zero,
              constraints: const BoxConstraints(),
            ),
            const Icon(Icons.expand_more),
          ],
        ),
        children: [
          ...subcats.map((sub) => _SubcatTile(subcat: sub, group: group, ref: ref)),
          if (subcats.isEmpty)
            const Padding(
              padding: EdgeInsets.fromLTRB(16, 4, 16, 12),
              child: Text('Sin subcategorías',
                  style: TextStyle(color: Colors.grey, fontSize: 12)),
            ),
        ],
      ),
    );
  }
}

class _SubcatTile extends StatelessWidget {
  final Map<String, dynamic> subcat;
  final Map<String, dynamic> group;
  final WidgetRef ref;

  const _SubcatTile({required this.subcat, required this.group, required this.ref});

  Color get _color {
    final hex = subcat['color'] as String? ?? '#6c757d';
    return Color(int.parse('FF${hex.replaceFirst('#', '')}', radix: 16));
  }

  Future<void> _delete(BuildContext context) async {
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (ctx) => AlertDialog(
        title: const Text('Eliminar categoría'),
        content: Text('¿Eliminar "${subcat['name']}"?'),
        actions: [
          TextButton(
              onPressed: () => Navigator.pop(ctx, false),
              child: const Text('Cancelar')),
          TextButton(
            onPressed: () => Navigator.pop(ctx, true),
            style: TextButton.styleFrom(foregroundColor: Colors.red),
            child: const Text('Eliminar'),
          ),
        ],
      ),
    );
    if (confirmed != true) return;

    try {
      final repo = ref.read(expenseRepositoryProvider);
      await repo.deleteCategory(subcat['id'] as int);
      ref.invalidate(allCategoriesProvider);
      ref.invalidate(categoriesProvider);
      ref.invalidate(incomeCategoriesProvider);
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('No se puede eliminar: tiene gastos asociados'),
            backgroundColor: context.semanticColors.danger,
          ),
        );
      }
    }
  }

  Future<void> _toggleHidden(BuildContext context, bool isHidden) async {
    try {
      final repo = ref.read(expenseRepositoryProvider);
      if (isHidden) {
        await repo.unhideCategory(subcat['id'] as int);
      } else {
        await repo.hideCategory(subcat['id'] as int);
      }
      ref.invalidate(allCategoriesProvider);
      ref.invalidate(categoriesProvider);
      ref.invalidate(incomeCategoriesProvider);
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: const Text('No se pudo actualizar la categoría'),
            backgroundColor: context.semanticColors.danger,
          ),
        );
      }
    }
  }

  Future<void> _editLimit(BuildContext context) async {
    final threshold = subcat['monthly_alert_threshold'] as String?;
    final result = await showDialog<({double? amount})>(
      context: context,
      builder: (_) => _LimitDialog(
        name: subcat['name'] as String,
        initial: threshold == null ? '' : apiAmountToInput(threshold),
      ),
    );
    if (result == null) return;
    try {
      await ref.read(expenseRepositoryProvider).setCategoryLimit(subcat['id'] as int, result.amount);
      ref.invalidate(allCategoriesProvider);
      ref.invalidate(categoriesProvider);
    } catch (e) {
      if (context.mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: const Text('No se pudo guardar el límite'),
            backgroundColor: context.semanticColors.danger,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final isSystem = subcat['is_system'] as bool? ?? false;
    final isHidden = subcat['is_hidden'] as bool? ?? false;
    final hasLimit = subcat['monthly_alert_threshold'] != null;
    final isOverThreshold = subcat['is_over_alert_threshold'] as bool? ?? false;

    return ListTile(
      dense: true,
      contentPadding: const EdgeInsets.symmetric(horizontal: 16),
      leading: CircleAvatar(
        radius: 12,
        backgroundColor: _color.withValues(alpha: isHidden ? 0.07 : 0.15),
        child: Icon(Icons.label_outline,
            size: 12, color: isHidden ? Colors.grey[400] : _color),
      ),
      title: Text(subcat['name'] as String,
          overflow: TextOverflow.ellipsis,
          style: TextStyle(
              fontSize: 13,
              color: isHidden ? Colors.grey[400] : null)),
      subtitle: isHidden
          ? const Text('Oculta para mí', style: TextStyle(fontSize: 11))
          : hasLimit
              ? _LimitProgress(
                  spent: subcat['current_month_spent'] as String? ?? '0',
                  limit: subcat['monthly_alert_threshold'] as String,
                  isOver: isOverThreshold,
                )
              : null,
      trailing: isSystem
          ? Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (subcat['type'] == 'EXPENSE') ...[
                  IconButton(
                    icon: Icon(
                        hasLimit ? Icons.notifications_active : Icons.notifications_none,
                        size: 18,
                        color: hasLimit
                            ? Theme.of(context).colorScheme.primary
                            : Colors.grey[600]),
                    tooltip: 'Límite mensual',
                    onPressed: () => _editLimit(context),
                    padding: EdgeInsets.zero,
                    constraints: const BoxConstraints(),
                  ),
                  const SizedBox(width: 12),
                ],
                IconButton(
                  icon: Icon(
                      isHidden ? Icons.visibility_outlined : Icons.visibility_off_outlined,
                      size: 18, color: Colors.grey[400]),
                  tooltip: isHidden ? 'Mostrar' : 'Ocultar para mí',
                  onPressed: () => _toggleHidden(context, isHidden),
                  padding: EdgeInsets.zero,
                  constraints: const BoxConstraints(),
                ),
              ],
            )
          : Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                IconButton(
                  icon: Icon(Icons.edit_outlined, size: 18, color: Colors.grey[600]),
                  tooltip: 'Editar subcategoría',
                  onPressed: () => showCategorySheet(context, ref,
                      parentGroup: group,
                      forceType: subcat['type'] as String,
                      existing: subcat),
                  padding: EdgeInsets.zero,
                  constraints: const BoxConstraints(),
                ),
                const SizedBox(width: 12),
                IconButton(
                  icon: Icon(Icons.delete_outline,
                      size: 18, color: Colors.grey[400]),
                  tooltip: 'Eliminar',
                  onPressed: () => _delete(context),
                  padding: EdgeInsets.zero,
                  constraints: const BoxConstraints(),
                ),
              ],
            ),
    );
  }
}

/// Límite mensual de una subcategoría del sistema; devuelve `amount: null` si se vacía (DT-120).
// Lo gastado contra el límite, siempre visible: naranja desde el 80 % (cuando llega
// la notificación) y rojo al superarlo.
class _LimitProgress extends StatelessWidget {
  final String spent;
  final String limit;
  final bool isOver;

  const _LimitProgress({
    required this.spent,
    required this.limit,
    required this.isOver,
  });

  @override
  Widget build(BuildContext context) {
    final spentValue = double.tryParse(spent) ?? 0;
    final limitValue = double.tryParse(limit) ?? 0;
    final isNear = !isOver && limitValue > 0 && spentValue >= limitValue * 0.8;
    final color = isOver
        ? context.semanticColors.danger
        : isNear
            ? context.semanticColors.dueSoon
            : Colors.grey[600];
    return Row(
      children: [
        if (isOver || isNear) ...[
          Icon(Icons.warning_amber_rounded, size: 12, color: color),
          const SizedBox(width: 4),
        ],
        Flexible(
          child: SensitiveText(
            '${formatArsString(spent)} de ${formatArsString(limit)} este mes',
            style: TextStyle(
              fontSize: 11,
              color: color,
              fontWeight: isOver || isNear ? FontWeight.w600 : null,
            ),
          ),
        ),
      ],
    );
  }
}

class _LimitDialog extends StatefulWidget {
  final String name;
  final String initial;

  const _LimitDialog({required this.name, required this.initial});

  @override
  State<_LimitDialog> createState() => _LimitDialogState();
}

class _LimitDialogState extends State<_LimitDialog> {
  late final _ctrl = TextEditingController(text: widget.initial);

  @override
  void dispose() {
    _ctrl.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: Text('Límite mensual de ${widget.name}'),
      content: TextField(
        controller: _ctrl,
        autofocus: true,
        keyboardType: const TextInputType.numberWithOptions(decimal: true),
        decoration: const InputDecoration(
          prefixText: '\$ ',
          hintText: 'Sin límite',
          helperText: 'Te avisamos cuando el gasto del mes lo supere. Dejalo vacío para quitarlo.',
          helperMaxLines: 3,
        ),
      ),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context), child: const Text('Cancelar')),
        FilledButton(
          onPressed: () {
            final text = _ctrl.text.trim();
            Navigator.pop(context, (amount: text.isEmpty ? null : parseArgentineAmount(text)));
          },
          child: const Text('Guardar'),
        ),
      ],
    );
  }
}

class _CategoryFormSheet extends ConsumerStatefulWidget {
  final Map<String, dynamic>? parentGroup;
  final String? forceType;
  final Map<String, dynamic>? existing;
  final VoidCallback onSaved;

  const _CategoryFormSheet({
    this.parentGroup,
    this.forceType,
    this.existing,
    required this.onSaved,
  });

  @override
  ConsumerState<_CategoryFormSheet> createState() => _CategoryFormSheetState();
}

class _CategoryFormSheetState extends ConsumerState<_CategoryFormSheet> {
  final _nameCtrl = TextEditingController();
  final _thresholdCtrl = TextEditingController();
  String _type = 'EXPENSE';
  String _color = '#6c757d';
  String _icon = 'bi-tag';
  bool _loading = false;
  String? _nameError;

  static const _colors = [
    '#dc3545', '#fd7e14', '#ffc107', '#28a745', '#20c997',
    '#0dcaf0', '#0d6efd', '#6610f2', '#d63384', '#6c757d',
  ];

  @override
  void initState() {
    super.initState();
    if (widget.forceType != null) _type = widget.forceType!;
    final existing = widget.existing;
    if (existing != null) {
      _nameCtrl.text = existing['name'] as String? ?? '';
      _color = existing['color'] as String? ?? _color;
      _icon = existing['icon'] as String? ?? _icon;
      final threshold = existing['monthly_alert_threshold'] as String?;
      if (threshold != null) _thresholdCtrl.text = apiAmountToInput(threshold);
    }
  }

  @override
  void dispose() {
    _nameCtrl.dispose();
    _thresholdCtrl.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (_nameCtrl.text.trim().isEmpty) {
      setState(() => _nameError = 'Ingresá un nombre');
      return;
    }
    setState(() {
      _nameError = null;
      _loading = true;
    });

    final existing = widget.existing;
    final hasThreshold = widget.parentGroup != null && _type == 'EXPENSE';
    final thresholdText = _thresholdCtrl.text.trim();
    // El serializer valida el umbral contra type y parent, así que se mandan
    // también al editar. Al editar, el campo vacío borra el umbral.
    final data = {
      'name': _nameCtrl.text.trim(),
      'type': _type,
      'color': _color,
      'icon': _icon,
      if (widget.parentGroup != null) 'parent': widget.parentGroup!['id'],
      if (hasThreshold && (thresholdText.isNotEmpty || existing != null))
        'monthly_alert_threshold':
            thresholdText.isEmpty ? null : parseArgentineAmount(thresholdText),
    };

    try {
      final repo = ref.read(expenseRepositoryProvider);
      if (existing != null) {
        await repo.updateCategory(existing['id'] as int, data);
      } else {
        await repo.createCategory(data);
      }
      if (mounted) Navigator.pop(context);
      widget.onSaved();
    } catch (e) {
      setState(() => _loading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    final isSubcat = widget.parentGroup != null;
    final isEdit = widget.existing != null;
    final title = isEdit
        ? (isSubcat ? 'Editar subcategoría' : 'Editar grupo')
        : isSubcat
            ? 'Nueva subcategoría en "${widget.parentGroup!['name']}"'
            : 'Nuevo grupo de categoría';

    return Padding(
      padding: EdgeInsets.only(
        bottom: MediaQuery.of(context).viewInsets.bottom,
        left: 16, right: 16, top: 20,
      ),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(title,
              style: const TextStyle(
                  fontSize: 16, fontWeight: FontWeight.bold)),
          const SizedBox(height: 16),
          TextField(
            controller: _nameCtrl,
            autofocus: !isEdit,
            decoration: InputDecoration(
              labelText: 'Nombre *',
              errorText: _nameError,
            ),
            onChanged: (_) {
              if (_nameError != null) setState(() => _nameError = null);
            },
          ),
          const SizedBox(height: 16),
          if (!isSubcat && widget.forceType == null) ...[
            DropdownButtonFormField<String>(
              value: _type,
              decoration: const InputDecoration(
                labelText: 'Tipo',
              ),
              items: const [
                DropdownMenuItem(value: 'EXPENSE', child: Text('Gasto')),
                DropdownMenuItem(value: 'INCOME', child: Text('Ingreso')),
              ],
              onChanged: (v) => setState(() => _type = v ?? 'EXPENSE'),
            ),
            const SizedBox(height: 16),
          ],
          Text('Color',
              style: TextStyle(fontSize: 13, color: Colors.grey[600])),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: _colors.map((hex) {
              final c = Color(
                  int.parse('FF${hex.replaceFirst('#', '')}', radix: 16));
              final selected = _color == hex;
              return Semantics(
                label: categoryColorName(hex),
                button: true,
                selected: selected,
                child: GestureDetector(
                  onTap: () => setState(() => _color = hex),
                  child: SizedBox(
                    width: 44,
                    height: 44,
                    child: Center(
                      child: Container(
                        width: 32,
                        height: 32,
                        decoration: BoxDecoration(
                          color: c,
                          shape: BoxShape.circle,
                          border: selected
                              ? Border.all(color: Colors.black, width: 3)
                              : null,
                        ),
                        child: selected
                            ? const Icon(Icons.check,
                                color: Colors.white, size: 16)
                            : null,
                      ),
                    ),
                  ),
                ),
              );
            }).toList(),
          ),
          const SizedBox(height: 16),
          Text('Ícono',
              style: TextStyle(fontSize: 13, color: Colors.grey[600])),
          const SizedBox(height: 8),
          SizedBox(
            height: 96,
            child: GridView.builder(
              scrollDirection: Axis.horizontal,
              gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                crossAxisCount: 2,
                mainAxisSpacing: 8,
                crossAxisSpacing: 8,
                childAspectRatio: 1,
              ),
              itemCount: categoryIconChoices.length,
              itemBuilder: (context, index) {
                final name = categoryIconChoices[index];
                final selected = _icon == name;
                final c = Color(
                    int.parse('FF${_color.replaceFirst('#', '')}', radix: 16));
                return Semantics(
                  label: categoryIconName(name),
                  button: true,
                  selected: selected,
                  child: GestureDetector(
                    onTap: () => setState(() => _icon = name),
                    child: Center(
                      child: Container(
                        width: 40,
                        height: 40,
                        decoration: BoxDecoration(
                          color: selected
                              ? c.withValues(alpha: 0.2)
                              : Colors.grey.withValues(alpha: 0.07),
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(
                            color: selected ? c : Colors.transparent,
                            width: 2,
                          ),
                        ),
                        child: Icon(
                          categoryIconFromName(name),
                          color: selected ? c : Colors.grey[600],
                          size: 20,
                        ),
                      ),
                    ),
                  ),
                );
              },
            ),
          ),
          if (widget.parentGroup != null && _type == 'EXPENSE') ...[
            const SizedBox(height: 16),
            TextField(
              controller: _thresholdCtrl,
              keyboardType: const TextInputType.numberWithOptions(decimal: true),
              decoration: const InputDecoration(
                labelText: 'Umbral de alerta mensual (opcional)',
                prefixText: '\$ ',
                helperText: 'Te avisamos cuando el gasto del mes la supere',
              ),
            ),
          ],
          const SizedBox(height: 20),
          SizedBox(
            width: double.infinity,
            child: FilledButton(
              onPressed: _loading ? null : _submit,
              child: _loading
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(strokeWidth: 2))
                  : Text(isEdit ? 'Guardar' : 'Crear'),
            ),
          ),
          const SizedBox(height: 16),
        ],
      ),
    );
  }
}
