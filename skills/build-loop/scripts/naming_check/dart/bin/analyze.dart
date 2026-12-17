import 'dart:convert';
import 'dart:io';
import 'package:analyzer/dart/analysis/analysis_context_collection.dart';
import 'package:analyzer/dart/analysis/results.dart';
import 'package:analyzer/dart/ast/ast.dart';
import 'package:analyzer/dart/ast/visitor.dart';
import 'package:analyzer/dart/element/element.dart';

Element canonical(Element element) =>
    element is PropertyAccessorElement ? element.variable : element;

class Inventory extends GeneralizingAstVisitor<void> {
  final ResolvedUnitResult unit;
  final List<Map<String, dynamic>> rows;
  final Map<Element, Map<String, dynamic>> declarations;
  final List<(Element, Map<String, dynamic>)> references;
  final Set<Element> seen = {};
  final List<String> scopes = [];
  Inventory(this.unit, this.rows, this.declarations, this.references);

  Map<String, dynamic> position(int offset) {
    final location = unit.lineInfo.getLocation(offset);
    return {'line': location.lineNumber, 'column': location.columnNumber - 1};
  }

  String classOf(AstNode node) {
    AstNode? current = node.parent;
    while (current != null) {
      if (current is ClassDeclaration ||
          current is MixinDeclaration ||
          current is EnumDeclaration ||
          current is ExtensionDeclaration ||
          current is ExtensionTypeDeclaration) {
        return (current as Declaration).declaredFragment?.name ?? '<extension>';
      }
      current = current.parent;
    }
    return '';
  }

  int blockOf(AstNode node) {
    AstNode? current = node.parent;
    while (current != null) {
      if (current is Block) return current.offset;
      if (current is MethodDeclaration && current.body is BlockFunctionBody)
        return (current.body as BlockFunctionBody).block.offset;
      if (current is FunctionDeclaration &&
          current.functionExpression.body is BlockFunctionBody)
        return (current.functionExpression.body as BlockFunctionBody)
            .block
            .offset;
      current = current.parent;
    }
    return 0;
  }

  int complexity(AstNode node) {
    var count = 1;
    void walk(AstNode current) {
      if (current != node &&
          ((current is FunctionExpression && current.parent != node) ||
              current is FunctionDeclaration))
        return;
      if (current is IfStatement ||
          current is ForStatement ||
          current is WhileStatement ||
          current is DoStatement ||
          current is CatchClause ||
          current is ConditionalExpression ||
          current is SwitchCase ||
          (current is BinaryExpression &&
              ['&&', '||', '??'].contains(current.operator.lexeme)))
        count++;
      for (final child in current.childEntities.whereType<AstNode>()) {
        walk(child);
      }
    }

    walk(node);
    return count;
  }

  @override
  void visitNode(AstNode node) {
    Fragment? fragment;
    if (node is Declaration) fragment = node.declaredFragment;
    if (node is FormalParameter) fragment = node.declaredFragment;
    if (node is DeclaredVariablePattern) fragment = node.declaredFragment;
    final element = fragment?.element;
    final name = fragment?.name;
    final offset = fragment?.nameOffset;
    var pushed = false;
    if (element != null &&
        name != null &&
        offset != null &&
        seen.add(element)) {
      final local =
          element is LocalVariableElement ||
          element is FormalParameterElement ||
          element.enclosingElement is ExecutableElement;
      final kind = element is TypeParameterElement
          ? 'type_parameter'
          : element is FormalParameterElement
          ? 'parameter'
          : element is LocalVariableElement
          ? 'local'
          : node is EnumConstantDeclaration
          ? 'field'
          : node is VariableDeclaration || node is DeclaredIdentifier
          ? (local ? 'local' : 'field')
          : node is MethodDeclaration
          ? (node.isGetter
                ? 'getter'
                : node.isSetter
                ? 'setter'
                : 'function')
          : node is FunctionDeclaration
          ? (node.isGetter ? 'getter' : 'function')
          : node is ConstructorDeclaration
          ? 'constructor'
          : 'type';
      final start = position(offset);
      final end = position(node.end);
      final row = <String, dynamic>{
        'name': name,
        'kind': kind,
        'visibility': local
            ? 'local'
            : name.startsWith('_')
            ? 'library'
            : 'public',
        'line': start['line'],
        'column': start['column'],
        'end_line': end['line'],
        'end_column': end['column'],
        'scope': scopes.join('.'),
        'qualified': [...scopes, name].join('.'),
        'block': blockOf(node),
        'class_scope': classOf(node),
        'references': <Map<String, dynamic>>[],
        'complexity': kind == 'function' || kind == 'constructor'
            ? complexity(node)
            : 0,
        'signature': unit.content.substring(node.offset, offset + name.length),
        'overridable': node is MethodDeclaration && !node.isStatic,
        'resolver': 'analyzer-10.0.1',
      };
rows.add(row);
      declarations[canonical(element)] = row;
      if (kind == 'type' ||
          kind == 'function' ||
          kind == 'constructor' ||
          kind == 'getter') {
        scopes.add(name);
        pushed = true;
      }
    }
    if (node is FunctionExpression && node.parent is! FunctionDeclaration) {
      scopes.add('<callback@${node.offset}>');
      pushed = true;
    }
    if (node is SimpleIdentifier &&
        !node.inDeclarationContext() &&
        node.element != null) {
      references.add((
        canonical(node.element!),
        {
          ...position(node.offset),
          'scope': scopes.join('.'),
          'block': blockOf(node),
          'class_scope': classOf(node),
        },
      ));
    }
    super.visitNode(node);
    if (pushed) scopes.removeLast();
  }
}

Future<void> main(List<String> args) async {
  AnalysisContextCollection? collection;
  try {
    final root = Directory(args[0]).absolute.path;
    final files = (jsonDecode(File(args[1]).readAsStringSync()) as List)
        .cast<String>();
    collection = AnalysisContextCollection(includedPaths: [root]);
    final rows = <Map<String, dynamic>>[];
    final declarations = <Element, Map<String, dynamic>>{};
    final references = <(Element, Map<String, dynamic>)>[];
    final exported = <Element>{};
    for (final path in files) {
      final result = await collection
          .contextFor('$root/$path')
          .currentSession
          .getResolvedUnit('$root/$path');
      if (result is! ResolvedUnitResult)
        throw StateError('Unresolved unit: $path (${result.runtimeType})');
      final syntaxErrors = result.diagnostics
          .where((e) => e.diagnosticCode.severity.name == 'ERROR')
          .toList();
      if (syntaxErrors.isNotEmpty)
        throw StateError('Resolution errors in $path: $syntaxErrors');
      for (final directive
          in result.unit.directives.whereType<ExportDirective>()) {
        final library = directive.libraryExport?.exportedLibrary;
        if (library != null) {
          final names = Map<String, Element>.from(
            library.exportNamespace.definedNames2,
          );
          for (final combinator in directive.libraryExport!.combinators) {
            if (combinator is ShowElementCombinator)
              names.removeWhere(
                (key, value) => !combinator.shownNames.contains(key),
              );
            if (combinator is HideElementCombinator)
              names.removeWhere(
                (key, value) => combinator.hiddenNames.contains(key),
              );
          }
          exported.addAll(names.values);
        }
      }
      final first = rows.length;
      final firstRef = references.length;
      result.unit.accept(Inventory(result, rows, declarations, references));
      for (final row in rows.skip(first)) {
        row['path'] = path;
        row['module'] = result.libraryElement.uri.path.replaceFirst('$root/', '');
      }
      for (var i = firstRef; i < references.length; i++) {
        references[i].$2['path'] = path;
        references[i].$2['module'] = result.libraryElement.uri.path.replaceFirst('$root/', '');
      }
    }
    for (final entry in declarations.entries) {
      if (exported.contains(entry.key)) entry.value['visibility'] = 'exported';
    }
    for (final (element, location) in references) {
      final row = declarations[element];
      if (row != null) (row['references'] as List).add(location);
    }
    stdout.writeln(
      jsonEncode({
        'version': 1,
        'declarations': rows,
        'coverage': 'references-within-analyzed-set',
        'complexity': 'AST branch count; nested functions excluded',
      }),
    );
  } catch (error, stack) {
    stderr.writeln('naming Dart resolver: $error\n$stack');
    exitCode = 2;
  } finally {
    await collection?.dispose();
  }
}
