"""
Code Runner Service
Secure execution of user code using Docker containers
"""

import docker
import tempfile
import os
from typing import Dict, List, Any, Optional


class CodeRunnerService:

    def __init__(self):
        self._client = None

        self.timeout_limit = 30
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

    @property
    def client(self):
        if self._client is None:
            self._client = docker.from_env()

        return self._client

    def run_code(
        self,
        code: str,
        language: str,
        test_cases: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:

        if language not in self.language_configs:
            return {
                'status': 'error',
                'output': f'Unsupported language: {language}'
            }

        execution_result = self._execute_code_in_container(code, language)

        if test_cases:
            execution_result['test_results'] = self._run_test_cases(
                code,
                language,
                test_cases
            )

        return execution_result

    def _execute_code_in_container(
        self,
        code: str,
        language: str
    ) -> Dict[str, Any]:

        config = self.language_configs[language]

        temp_dir = tempfile.mkdtemp()

        file_path = os.path.join(temp_dir, config['filename'])

        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(code)

            container = self.client.containers.run(
                image=config['image'],
                command=config['run_command'],
                volumes={
                    temp_dir: {
                        'bind': '/code',
                        'mode': 'rw'
                    }
                },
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

            if exit_code == 0:
                status = 'passed'
            else:
                status = self._detect_error_type(logs, language)

            return {
                'status': status,
                'output': logs,
                'exit_code': exit_code
            }

        except Exception as e:
            return {
                'status': 'error',
                'output': str(e),
                'exit_code': -1
            }

        finally:
            try:
                if os.path.exists(file_path):
                    os.remove(file_path)

                if os.path.exists(temp_dir):
                    os.rmdir(temp_dir)

            except:
                pass

    def _detect_error_type(self, logs: str, language: str) -> str:

        log_lower = logs.lower()

        if (
            'error:' in log_lower or
            'syntax error' in log_lower or
            'compilation terminated' in log_lower or
            'javac' in log_lower or
            'gcc' in log_lower or
            'g++' in log_lower
        ):
            return 'compilation_error'

        if (
            'segmentation fault' in log_lower or
            'core dumped' in log_lower or
            'null pointer' in log_lower or
            'division by zero' in log_lower
        ):
            return 'runtime_error'

        return 'runtime_error'

    def _run_test_cases(
        self,
        code: str,
        language: str,
        test_cases: List[Dict]
    ) -> Dict[str, Any]:

        results = []

        passed_count = 0

        for i, test_case in enumerate(test_cases):

            input_data = test_case.get('input', '')
            expected_output = test_case.get('expected', '').strip()

            modified_code = self._prepare_code_for_input(
                code,
                language,
                input_data
            )

            execution_result = self._execute_code_in_container(
                modified_code,
                language
            )

            actual_output = execution_result.get(
                'output',
                ''
            ).strip()

            passed = actual_output == expected_output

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

        score = (
            (passed_count / total_tests) * 100
            if total_tests > 0
            else 0
        )

        return {
            'total_tests': total_tests,
            'passed_tests': passed_count,
            'failed_tests': total_tests - passed_count,
            'score': score,
            'results': results
        }

    def _prepare_code_for_input(
        self,
        code: str,
        language: str,
        input_data: str
    ) -> str:

        if not input_data:
            return code

        if language == 'python':

            escaped_input = input_data.replace("\\", "\\\\").replace('"', '\\"')

            wrapper_code = f'''
import sys
from io import StringIO

input_data = """{escaped_input}"""

sys.stdin = StringIO(input_data)

{code}
'''

            return wrapper_code

        elif language == 'java':

            escaped_input = input_data.replace("\\", "\\\\").replace('"', '\\"')

            indented_code = self._indent_code(code)

            wrapper_code = f'''
import java.io.*;

public class Main {{

    public static void main(String[] args) throws Exception {{

        String input = "{escaped_input}";

        System.setIn(
            new ByteArrayInputStream(input.getBytes())
        );

{indented_code}

    }}
}}
'''

            return wrapper_code

        elif language in ['c', 'cpp']:

            escaped_input = input_data.replace("\\", "\\\\").replace('"', '\\"')

            indented_code = self._indent_code(code)

            wrapper_code = f'''
#include <stdio.h>
#include <stdlib.h>

int main() {{

    FILE *fp = fopen("input.txt", "w");

    fprintf(fp, "{escaped_input}");

    fclose(fp);

    freopen("input.txt", "r", stdin);

{indented_code}

    return 0;
}}
'''

            return wrapper_code

        return code

    def _indent_code(self, code: str, spaces: int = 8) -> str:

        indent = ' ' * spaces

        lines = code.splitlines()

        return '\n'.join(
            indent + line if line.strip() else line
            for line in lines
        )


# Singleton instance
code_runner_service = CodeRunnerService()