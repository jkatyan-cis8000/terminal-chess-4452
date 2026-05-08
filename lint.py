#!/usr/bin/env python3
"""Lint tool to enforce layered architecture rules for terminal chess."""

import ast
import os
import sys
from pathlib import Path
from typing import Dict, List, Tuple


# Layer definitions (order matters - earlier layers can be imported by later ones)
LAYERS = ['types', 'config', 'utils', 'providers', 'repo', 'service', 'runtime', 'ui']

# Layer dependencies (each layer can only import from earlier layers)
LAYER_DEPS = {
    'types': [],
    'config': ['types'],
    'utils': ['types', 'config'],
    'providers': ['types', 'config', 'utils'],
    'repo': ['types', 'config', 'utils', 'providers'],
    'service': ['types', 'config', 'utils', 'providers', 'repo'],
    'runtime': ['types', 'config', 'utils', 'providers', 'repo', 'service'],
    'ui': ['types', 'config', 'utils', 'providers', 'repo', 'service', 'runtime'],
}

MAX_LINE_COUNT = 300
SRC_DIR = Path('/workspace/terminal-chess-4452/src')


class Violation:
    """Represents a lint violation."""
    
    def __init__(self, file_path: str, line: int, description: str, fix: str):
        self.file_path = file_path
        self.line = line
        self.description = description
        self.fix = fix


def get_layer_from_path(file_path: Path) -> str:
    """Get layer name from file path."""
    rel_path = file_path.relative_to(SRC_DIR)
    parts = rel_path.parts
    if len(parts) > 0:
        return parts[0]
    return ''


def get_imports(file_path: Path) -> List[Tuple[str, int]]:
    """Extract imports from a Python file."""
    imports = []
    try:
        with open(file_path, 'r') as f:
            tree = ast.parse(f.read(), filename=str(file_path))
    except SyntaxError:
        return imports
    
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            module = node.module or ''
            imports.append((module, node.lineno))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.append((alias.name, node.lineno))
    
    return imports


def validate_layer(file_path: Path) -> List[Violation]:
    """Validate file is in correct layer directory."""
    violations = []
    rel_path = file_path.relative_to(SRC_DIR)
    parts = rel_path.parts
    
    if len(parts) < 2:
        violations.append(Violation(
            str(file_path),
            1,
            'File is not inside a layer directory',
            'Move file to src/<layer>/'
        ))
        return violations
    
    layer = parts[0]
    if layer not in LAYERS:
        violations.append(Violation(
            str(file_path),
            1,
            f'Layer directory "{layer}" is not in allowed layers: {LAYERS}',
            f'Rename directory to one of: {", ".join(LAYERS)}'
        ))
    
    return violations


def validate_line_count(file_path: Path) -> List[Violation]:
    """Validate file doesn't exceed max line count."""
    violations = []
    try:
        with open(file_path, 'r') as f:
            lines = f.readlines()
        
        if len(lines) > MAX_LINE_COUNT:
            violations.append(Violation(
                str(file_path),
                len(lines),
                f'File has {len(lines)} lines, exceeds maximum of {MAX_LINE_COUNT}',
                'Split file into smaller modules or reduce code'
            ))
    except Exception:
        pass
    
    return violations


def validate_imports(file_path: Path) -> List[Violation]:
    """Validate imports respect layer architecture."""
    violations = []
    current_layer = get_layer_from_path(file_path)
    
    if not current_layer or current_layer not in LAYERS:
        return violations
    
    allowed_deps = LAYER_DEPS.get(current_layer, [])
    
    imports = get_imports(file_path)
    
    for module, line_num in imports:
        if not module.startswith('src.'):
            continue
        
        parts = module.split('.')
        if len(parts) < 2:
            continue
        
        imported_layer = parts[1]
        
        if imported_layer not in LAYERS:
            continue
        
        if imported_layer not in allowed_deps:
            violations.append(Violation(
                str(file_path),
                line_num,
                f'Layer "{current_layer}" cannot import from layer "{imported_layer}"',
                f'Remove import of src.{imported_layer}.* or move to a layer that allows this dependency'
            ))
    
    return violations


def find_py_files() -> List[Path]:
    """Find all Python files in src/."""
    return list(SRC_DIR.glob('**/*.py'))


def main():
    """Main lint function."""
    violations = []
    py_files = find_py_files()
    
    for file_path in py_files:
        violations.extend(validate_layer(file_path))
        violations.extend(validate_line_count(file_path))
        violations.extend(validate_imports(file_path))
    
    if violations:
        print('Lint failed with violations:\n')
        for v in violations:
            print(f'{v.file_path}:{v.line}:')
            print(f'  {v.description}')
            print(f'  Fix: {v.fix}')
            print()
        
        print(f'Total violations: {len(violations)}')
        sys.exit(1)
    else:
        print('Lint passed!')
        sys.exit(0)


if __name__ == '__main__':
    main()
