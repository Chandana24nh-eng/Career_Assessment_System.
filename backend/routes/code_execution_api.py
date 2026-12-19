from flask import Blueprint, jsonify, request
from services.code_runner_service import code_runner_service

bp = Blueprint('code_execution', __name__, url_prefix='/api/code')

@bp.route('/run', methods=['POST'])
def run_code():
    """Run code and return the output"""
    try:
        data = request.get_json()
        code = data.get('code', '')
        language = data.get('language', 'python').lower()
        test_input = data.get('input', None)
        test_cases = data.get('testCases', [])

        if not code:
            return jsonify({'error': 'No code provided'}), 400

        # Execute code using the code runner service
        result = code_runner_service.run_code(code, language, test_cases if test_cases else None, stdin_input=test_input)

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/submit', methods=['POST'])
def submit_code():
    """Submit code for evaluation with scoring"""
    try:
        data = request.get_json()
        code = data.get('code', '')
        language = data.get('language', 'python').lower()
        test_cases = data.get('testCases', [])

        if not code:
            return jsonify({'error': 'No code provided'}), 400

        if not test_cases:
            return jsonify({'error': 'No test cases provided'}), 400

        # Run code with test cases
        result = code_runner_service.run_code(code, language, test_cases)

        # Calculate comprehensive result
        response = {
            'language': language,
            'code': code,
            'execution_result': result
        }

        # Add scoring information if test results exist
        if 'test_results' in result:
            test_results = result['test_results']
            score = test_results.get('score', 0)

            # Determine overall status based on scoring and execution results
            if result.get('status') == 'compilation_error':
                overall_status = 'compilation_error'
                # For compilation errors, score should be 0
                score = 0
            elif any(r['status'] == 'time_limit_exceeded' for r in test_results.get('results', [])):
                overall_status = 'time_limit_exceeded'
            elif any(r['status'] == 'runtime_error' for r in test_results.get('results', [])):
                overall_status = 'runtime_error'
                # For runtime errors, cap score at 20%
                if score > 20:
                    score = 20
            elif score == 100:
                overall_status = 'passed_all_tests'
            elif score > 0:
                overall_status = 'partial_success'
            else:
                overall_status = 'failed_all_tests'

            response['overall_status'] = overall_status
            response['score'] = score

        return jsonify(response)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/languages', methods=['GET'])
def get_supported_languages():
    """Get list of supported programming languages"""
    supported_languages = [
        {'name': 'Python', 'value': 'python', 'version': '3.9'},
        {'name': 'Java', 'value': 'java', 'version': '11'},
        {'name': 'JavaScript', 'value': 'javascript', 'version': '16'},
        {'name': 'C', 'value': 'c', 'version': '11'},
        {'name': 'C++', 'value': 'cpp', 'version': '17'}
    ]

    return jsonify({
        'languages': supported_languages,
        'total': len(supported_languages)
    })

@bp.route('/test-result', methods=['POST'])
def evaluate_test_result():
    """Evaluate a single test result"""
    try:
        data = request.get_json()
        actual_output = data.get('actualOutput', '')
        expected_output = data.get('expectedOutput', '')

        # Simple output comparison
        passed = actual_output.strip() == expected_output.strip()

        return jsonify({
            'passed': passed,
            'actual': actual_output,
            'expected': expected_output,
            'match': passed
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/run-with-input', methods=['POST'])
def run_code_with_custom_input():
    """Run code with custom input for practice mode"""
    try:
        data = request.get_json()
        code = data.get('code', '')
        language = data.get('language', 'python').lower()
        custom_input = data.get('input', '')

        if not code:
            return jsonify({'error': 'No code provided'}), 400

        # Execute code using the code runner service
        # For now, we'll run the code as is; input handling would require more complex implementation
        result = code_runner_service.run_code(code, language)

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500