"""
Code Runner Service
Executes user code safely using Docker when available, with automatic local subprocess fallback.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Dict, List, Any, Optional

try:
    import docker
except Exception:
    docker = None


class CodeRunnerService:
    def __init__(self):
        self._client = None
        self._docker_checked = False
        self._docker_available = False
        self.timeout_limit = 10
        self.memory_limit = "256m"

        self.language_configs = {
            'python': {
                'image': 'python:3.9-alpine',
                'extension': 'py',
                'filename': 'code.py',
                'run_command': 'python /code/code.py'
            },
            'java': {
                'image': 'openjdk:11-jdk-slim',
                'extension': 'java',
                'filename': 'Main.java',
                'run_command': 'bash -c "javac /code/Main.java && java -cp /code Main"'
            },
            'javascript': {
                'image': 'node:16-alpine',
                'extension': 'js',
                'filename': 'code.js',
                'run_command': 'node /code/code.js'
            },
            'c': {
                'image': 'gcc:latest',
                'extension': 'c',
                'filename': 'code.c',
                'run_command': 'bash -c "cd /code && gcc code.c -o code && ./code"'
            },
            'cpp': {
                'image': 'gcc:latest',
                'extension': 'cpp',
                'filename': 'code.cpp',
                'run_command': 'bash -c "cd /code && g++ code.cpp -o code && ./code"'
            }
        }

    def _is_docker_available(self) -> bool:
        if self._docker_checked:
            return self._docker_available
        self._docker_checked = True
        if docker is None:
            self._docker_available = False
            return False
        try:
            self._client = docker.from_env()
            self._client.ping()
            self._docker_available = True
        except Exception:
            self._docker_available = False
            self._client = None
        return self._docker_available

    def _normalize_test_cases(self, test_cases: Any) -> List[Dict]:
        if not test_cases:
            return []
        if isinstance(test_cases, dict):
            normalized = []
            for key in ('visible', 'hidden'):
                items = test_cases.get(key, [])
                if isinstance(items, list):
                    normalized.extend(items)
            return normalized
        if isinstance(test_cases, list):
            return test_cases
        return []

    def run_code(
        self,
        code: str,
        language: str,
        test_cases: Optional[Any] = None,
        stdin_input: Optional[str] = None,
    ) -> Dict[str, Any]:
        language = (language or 'python').lower()
        if language == 'c++':
            language = 'cpp'

        if language not in self.language_configs:
            return {
                'status': 'error',
                'output': f'Unsupported language for live execution ({language}). Your code has been saved for assessment evaluation.',
                'exit_code': -1
            }

        start = time.time()
        execution_result = self._execute_code(code, language, stdin_input or '')
        execution_result['execution_time'] = round(time.time() - start, 3)

        norm_cases = self._normalize_test_cases(test_cases)
        if norm_cases:
            execution_result['test_results'] = self._run_test_cases(code, language, norm_cases)

        return execution_result

    def _execute_code(self, code: str, language: str, stdin_input: str = '') -> Dict[str, Any]:
        if self._is_docker_available():
            prepared = self._prepare_code_for_input(code, language, stdin_input)
            return self._execute_code_in_container(prepared, language)
        return self._execute_code_locally(code, language, stdin_input)

    def _execute_code_locally(self, code: str, language: str, stdin_input: str = '') -> Dict[str, Any]:
        temp_dir = tempfile.mkdtemp(prefix='coderunner_')
        config = self.language_configs[language]
        file_path = os.path.join(temp_dir, config['filename'])

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(code)

            if language == 'python':
                cmd = [sys.executable, file_path]
            elif language == 'javascript':
                node_bin = shutil.which('node')
                if not node_bin:
                    return {'status': 'error', 'output': 'Node.js runtime not found on PATH.', 'exit_code': -1}
                cmd = [node_bin, file_path]
            elif language == 'java':
                javac_bin = shutil.which('javac')
                java_bin = shutil.which('java')
                if not javac_bin or not java_bin:
                    return {'status': 'error', 'output': 'Java JDK (javac/java) not found on PATH.', 'exit_code': -1}
                comp = subprocess.run([javac_bin, file_path], cwd=temp_dir, capture_output=True, text=True, timeout=self.timeout_limit)
                if comp.returncode != 0:
                    return {'status': 'compilation_error', 'output': comp.stderr or comp.stdout, 'exit_code': comp.returncode}
                cmd = [java_bin, '-cp', temp_dir, 'Main']
            elif language in ('c', 'cpp'):
                compiler = shutil.which('gcc' if language == 'c' else 'g++')
                if not compiler:
                    return {'status': 'error', 'output': f'{language.upper()} compiler not found on PATH.', 'exit_code': -1}
                exe_path = os.path.join(temp_dir, 'prog.exe' if os.name == 'nt' else 'prog')
                comp = subprocess.run([compiler, file_path, '-o', exe_path], cwd=temp_dir, capture_output=True, text=True, timeout=self.timeout_limit)
                if comp.returncode != 0:
                    return {'status': 'compilation_error', 'output': comp.stderr or comp.stdout, 'exit_code': comp.returncode}
                cmd = [exe_path]
            else:
                return {'status': 'error', 'output': f'Unsupported language: {language}', 'exit_code': -1}

            proc = subprocess.run(
                cmd,
                cwd=temp_dir,
                input=stdin_input,
                capture_output=True,
                text=True,
                timeout=self.timeout_limit,
            )
            combined = (proc.stdout or '') + (('\n' + proc.stderr) if proc.stderr else '')
            if proc.returncode == 0:
                return {'status': 'passed', 'output': combined.strip() or '(No output)', 'exit_code': 0}
            return {
                'status': self._detect_error_type(combined, language),
                'output': combined.strip() or f'Exited with code {proc.returncode}',
                'exit_code': proc.returncode,
            }
        except subprocess.TimeoutExpired:
            return {'status': 'time_limit_exceeded', 'output': f'Execution timed out after {self.timeout_limit}s.', 'exit_code': -1}
        except Exception as e:
            return {'status': 'error', 'output': str(e), 'exit_code': -1}
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def _execute_code_in_container(self, code: str, language: str) -> Dict[str, Any]:
        config = self.language_configs[language]
        temp_dir = tempfile.mkdtemp()
        file_path = os.path.join(temp_dir, config['filename'])

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(code)

            container = self._client.containers.run(
                image=config['image'],
                command=config['run_command'],
                volumes={temp_dir: {'bind': '/code', 'mode': 'rw'}},
                mem_limit=self.memory_limit,
                network_disabled=True,
                detach=True,
                stdout=True,
                stderr=True,
                remove=False
            )
            result = container.wait(timeout=self.timeout_limit)
            logs = container.logs().decode('utf-8')
            exit_code = result.get('StatusCode', -1)
            container.remove(force=True)

            status = 'passed' if exit_code == 0 else self._detect_error_type(logs, language)
            return {'status': status, 'output': logs, 'exit_code': exit_code}
        except Exception as e:
            return {'status': 'error', 'output': str(e), 'exit_code': -1}
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def _detect_error_type(self, logs: str, language: str) -> str:
        log_lower = logs.lower()
        if any(tok in log_lower for tok in ('error:', 'syntaxerror', 'syntax error', 'compilation terminated', 'javac', 'gcc', 'g++')):
            return 'compilation_error'
        return 'runtime_error'

    def _run_test_cases(self, code: str, language: str, test_cases: List[Dict]) -> Dict[str, Any]:
        results = []
        passed_count = 0

        for i, test_case in enumerate(test_cases):
            input_data = str(test_case.get('input', ''))
            expected_output = str(test_case.get('expected') if test_case.get('expected') is not None else test_case.get('output', '')).strip()

            execution_result = self._execute_code(code, language, input_data)
            actual_output = execution_result.get('output', '').strip()
            passed = (execution_result.get('status') == 'passed') and (actual_output == expected_output)

            if passed:
                passed_count += 1

            results.append({
                'test_case': i + 1,
                'input': input_data,
                'expected': expected_output,
                'actual': actual_output,
                'passed': passed,
                'status': execution_result.get('status')
            })

        total_tests = len(test_cases)
        score = (passed_count / total_tests) * 100 if total_tests > 0 else 0

        return {
            'total_tests': total_tests,
            'passed_tests': passed_count,
            'failed_tests': total_tests - passed_count,
            'score': score,
            'results': results
        }

    def _prepare_code_for_input(self, code: str, language: str, input_data: str) -> str:
        if not input_data:
            return code
        if language == 'python':
            escaped_input = input_data.replace("\\", "\\\\").replace('"', '\\"')
            return f'import sys\nfrom io import StringIO\nsys.stdin = StringIO("""{escaped_input}""")\n{code}\n'
        return code


# Singleton instance
code_runner_service = CodeRunnerService()
